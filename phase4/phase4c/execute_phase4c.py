"""Frozen Phase 4C four-arm generation runner. Evaluation is deliberately absent."""
from __future__ import annotations
import hashlib,importlib.util,json,os,sys,threading,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(ROOT/"SR-Agents"/"src"));sys.path.insert(0,str(ROOT/"phase4"))
from openai import OpenAI
from sragents.infer.engines.direct import DirectEngine
from sragents.corpus import load_corpus_dict
from execution.answer_normalizer import normalize_outcome
from execution.consensus import decide_consensus,NEEDS_VERIFIER
from execution.verifier_contract import build_verifier_prompt,parse_verifier_response

OUT=ROOT/"phase4"/"phase4c"; INF=OUT/"inference"; MODEL="deepseek-v4-flash"; TEMP=0.7; MAXTOK=4096; PORT=8787
def load_json(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def atomic(p,value):
    p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+".tmp");tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");tmp.replace(p)
def write_jsonl(p,rows):
    p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+".tmp");tmp.write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in rows),encoding="utf-8");tmp.replace(p)
def append_jsonl(p,row):
    with p.open("a",encoding="utf-8",newline="\n") as handle:
        handle.write(json.dumps(row,ensure_ascii=False)+"\n");handle.flush()
def sha256(p):
    digest=hashlib.sha256()
    with p.open("rb") as handle:
        for chunk in iter(lambda:handle.read(1024*1024),b""):digest.update(chunk)
    return digest.hexdigest()
def proxy_server(log):
    spec=importlib.util.spec_from_file_location("p4c_proxy",ROOT/"phase0r"/"telemetry"/"deepseek_telemetry_proxy.py");mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    proxy=mod.TelemetryProxy("https://api.deepseek.com",log,ROOT/"phase0r"/"telemetry"/"deepseek-v4-flash-pricing-snapshot.json");server=mod.TelemetryHTTPServer(("127.0.0.1",PORT),proxy);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();return server
def telemetry_since(log,offset):
    if not log.exists():return []
    rows=[json.loads(x) for x in log.read_text(encoding="utf-8").splitlines() if x.strip()];return rows[offset:]
def events_count(log):return len(log.read_text(encoding="utf-8").splitlines()) if log.exists() else 0
def direct_call(engine,instance,skills,client,log):
    before=events_count(log);t=time.perf_counter();result=engine.run(instance,skills,client,MODEL);return {"raw_output":result.raw_output,"transcript":result.transcript,"skill_ids_used":result.skill_ids_used,"wall_seconds":round(time.perf_counter()-t,6),"telemetry":telemetry_since(log,before)}
def verifier_call(question,skills,candidates,client,log):
    from sragents.llm import chat
    context="\n---\n".join(str(s.get("content","")) for s in skills); prompt=build_verifier_prompt(question=question,exact_skills_context=context,candidates=[normalize_outcome(x["raw_output"]) for x in candidates]);before=events_count(log);t=time.perf_counter();response=chat(client,MODEL,prompt,temperature=TEMP,max_tokens=MAXTOK);decision=parse_verifier_response(response,[normalize_outcome(x["raw_output"]) for x in candidates]);return {"raw_output":response,"decision":decision.status,"selected_index":decision.selected_index,"selected_raw":decision.selected_raw,"wall_seconds":round(time.perf_counter()-t,6),"telemetry":telemetry_since(log,before)}
def run_arm(name,instances,retrieval,corpus,consensus):
    arm=INF/name.lower();log=arm/"telemetry.jsonl";log.parent.mkdir(parents=True,exist_ok=True)
    output=arm/"outputs.jsonl"
    if log.exists() or output.exists():raise RuntimeError("refuse to overwrite immutable generation artifact")
    key=os.environ.get("DEEPSEEK_API_KEY")
    if not key:raise RuntimeError("DEEPSEEK_API_KEY missing")
    server=proxy_server(log);client=OpenAI(base_url=f"http://127.0.0.1:{PORT}",api_key=key,max_retries=2);engine=DirectEngine(temperature=TEMP,max_tokens=MAXTOK,thinking=False);rows=[]
    try:
      for inst in instances:
        iid=inst["instance_id"];ranked=retrieval[iid];skills=[corpus[x["skill_id"]] for x in ranked]
        input_inst={"instance_id":iid,"dataset":inst["dataset"],"question":inst["question"]}
        case={"instance_id":iid,"arm":name,"retrieved":ranked,"candidate_calls":[]}
        if not consensus:
            one=direct_call(engine,input_inst,skills,client,log);case["candidate_calls"]=[one];case["final_raw_output"]=one["raw_output"];case["selection_status"]="SINGLE_GENERATION";case["selected_candidate_index"]=1
        else:
            candidates=[direct_call(engine,input_inst,skills,client,log) for _ in range(3)];case["candidate_calls"]=candidates;norm=[normalize_outcome(x["raw_output"]) for x in candidates];decision=decide_consensus(norm);case["normalized"]=[{"value":x.normalized,"kind":x.kind,"source":x.source} for x in norm]
            if decision.status==NEEDS_VERIFIER:
                verifier=verifier_call(inst["question"],skills,candidates,client,log);case["verifier"]=verifier;case["final_raw_output"]=verifier["selected_raw"];case["selection_status"]=verifier["decision"];case["selected_candidate_index"]=verifier["selected_index"]
            else:
                case["final_raw_output"]=decision.selected_raw;case["selection_status"]=decision.status;case["selected_candidate_index"]=decision.selected_index
        rows.append(case);append_jsonl(output,case)
    finally:
      server.shutdown();server.server_close()
    return rows
def main():
    instances=load_json(OUT/"design40-instances.json");assert len(instances)==40
    bm=load_json(OUT/"retrieval"/"bm25-design40.json")["results"];ss=load_json(OUT/"retrieval"/"skillsight-design40.json")["results"]
    bmmap={x["instance_id"]:x["retrieved"][:1] for x in bm};ssmap={x["instance_id"]:x["retrieved"][:3] for x in ss};assert len(bmmap)==len(ssmap)==40
    corpus=load_corpus_dict(ROOT/"SR-Agents"/"data"/"bench"/"corpus"/"corpus.json")
    results={"B0":run_arm("B0",instances,bmmap,corpus,False),"A1":run_arm("A1",instances,ssmap,corpus,False),"A2":run_arm("A2",instances,bmmap,corpus,True),"A3":run_arm("A3",instances,ssmap,corpus,True)}
    report={"status":"COMPLETE_PRE_EVALUATION","design_ids":[x["instance_id"] for x in instances],"arms":{},"semantic_retries":0,"heldout_dev_reserve_sealed_access":0}
    for arm,rows in results.items():
        candidates=sum(len(x["candidate_calls"]) for x in rows);verifiers=sum(1 for x in rows if "verifier" in x);report["arms"][arm]={"cases":len(rows),"candidate_slots":candidates,"verifier_calls":verifiers,"missing_final_outputs":sum(not bool(x.get("final_raw_output")) for x in rows)}
    report["frozen_artifact_sha256"]={arm:{"outputs_jsonl":sha256(INF/arm.lower()/"outputs.jsonl"),"telemetry_jsonl":sha256(INF/arm.lower()/"telemetry.jsonl")} for arm in results}
    atomic(OUT/"generation-integrity-report.json",report);print(json.dumps(report))
if __name__=="__main__":main()
