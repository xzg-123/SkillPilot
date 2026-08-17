"""Frozen official TheoremQA evaluation and post-freeze Phase 4C analysis."""
from __future__ import annotations
import hashlib,json,math,statistics,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/"SR-Agents"/"src"));sys.path.insert(0,str(ROOT/"phase4"))
from sragents.evaluate.datasets.theoremqa import evaluate
OUT=ROOT/"phase4"/"phase4c";INF=OUT/"inference";PRICE=json.loads((ROOT/"phase0r"/"telemetry"/"deepseek-v4-flash-pricing-snapshot.json").read_text())
def rows(p):return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]
def atomic(p,x):
 p.parent.mkdir(parents=True,exist_ok=True);t=p.with_name(p.name+".tmp");t.write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");t.replace(p)
def percentile(v,p):return sorted(v)[max(0,math.ceil(p*len(v))-1)] if v else None
def usage(records):
 events=[e for r in records for c in r["candidate_calls"] for e in c.get("telemetry",[])]+[e for r in records for e in r.get("verifier",{}).get("telemetry",[])]
 def tot(k):return sum(e.get(k) or 0 for e in events)
 prompt,hit,miss,out=tot("prompt_tokens"),tot("prompt_cache_hit_tokens"),tot("prompt_cache_miss_tokens"),tot("completion_tokens")
 actual=sum(e.get("estimated_cost_usd") or 0 for e in events);normal=prompt/1e6*PRICE["cache_miss_input_per_1m"]+out/1e6*PRICE["output_per_1m"]
 lat=[r["candidate_calls"][0]["wall_seconds"] if len(r["candidate_calls"])==1 else sum(c["wall_seconds"] for c in r["candidate_calls"])+r.get("verifier",{}).get("wall_seconds",0) for r in records]
 return {"candidate_api_calls":sum(len(r["candidate_calls"]) for r in records),"verifier_api_calls":sum(1 for r in records if "verifier" in r),"total_upstream_calls":len(events),"prompt_tokens":prompt,"cache_hit_input_tokens":hit,"cache_miss_input_tokens":miss,"output_tokens":out,"total_tokens":tot("total_tokens"),"actual_estimated_cost_usd":actual,"normalized_no_cache_cost_usd":normal,"latency_seconds":{"median":statistics.median(lat),"mean":statistics.mean(lat),"p95":percentile(lat,.95)}}
def main():
 instances={x["instance_id"]:x for x in json.loads((OUT/"design40-instances.json").read_text(encoding="utf-8"))};assert len(instances)==40
 allrec={a:rows(INF/a.lower()/"outputs.jsonl") for a in ("B0","A1","A2","A3")};evaluated={}
 for arm,recs in allrec.items():
  ev=[]
  for r in recs:
   result=evaluate(r["final_raw_output"],instances[r["instance_id"]]);ev.append({"instance_id":r["instance_id"],"correct":bool(result["correct"]),"extracted_answer":result["extracted_answer"],"answer_type":result["answer_type"]})
  atomic(OUT/"evaluation"/(arm.lower()+"-eval.json"),{"arm":arm,"records":ev});evaluated[arm]={x["instance_id"]:x["correct"] for x in ev}
 base=evaluated["B0"];summary={}
 for arm in allrec:
  correct=sum(evaluated[arm].values());summary[arm]={"correct":correct,"total":40,"accuracy":correct/40,"delta_cases_vs_b0":correct-sum(base.values()),"delta_pp_vs_b0":(correct-sum(base.values()))/40*100}
 def paired(arm):
  vals={(x,y):0 for x in (True,False) for y in (True,False)}
  for i in base:vals[(base[i],evaluated[arm][i])]+=1
  return {"PASS_TO_PASS":vals[(True,True)],"PASS_TO_FAIL":vals[(True,False)],"FAIL_TO_PASS":vals[(False,True)],"FAIL_TO_FAIL":vals[(False,False)],"recoveries":vals[(False,True)],"regressions":vals[(True,False)],"net_gain":vals[(False,True)]-vals[(True,False)]}
 pairs={a:paired(a) for a in ("A1","A2","A3")};pairs["A3_vs_A1"]={"recoveries":sum(not evaluated["A1"][i] and evaluated["A3"][i] for i in base),"regressions":sum(evaluated["A1"][i] and not evaluated["A3"][i] for i in base)}
 a=lambda x:summary[x]["accuracy"]*100;factor={"retrieval_pp":((a("A1")-a("B0"))+(a("A3")-a("A2")))/2,"execution_pp":((a("A2")-a("B0"))+(a("A3")-a("A1")))/2,"interaction_pp":a("A3")-a("A2")-a("A1")+a("B0")}
 consensus={}
 for arm in ("A2","A3"):
  recs=allrec[arm];status=[r["selection_status"] for r in recs];norm=[n for r in recs for n in r.get("normalized",[])];consensus[arm]={"3_of_3":status.count("CONSENSUS_3_OF_3"),"2_of_3":status.count("CONSENSUS_2_OF_3"),"disagreement":sum("verifier" in r for r in recs),"verifier_calls":sum("verifier" in r for r in recs),"verifier_format_failures":status.count("VERIFIER_FORMAT_FAILURE"),"parse_fail_candidates":sum(n["value"]=="PARSE_FAIL" for n in norm),"cases_with_parse_fail":sum(any(n["value"]=="PARSE_FAIL" for n in r.get("normalized",[])) for r in recs),"selected_candidate_distribution":{str(i):sum(r["selected_candidate_index"]==i for r in recs) for i in (1,2,3)}}
 costs={a:usage(r) for a,r in allrec.items()};b0cost=costs["B0"]["normalized_no_cache_cost_usd"]
 for a0 in costs:costs[a0]["normalized_multiplier_vs_b0"]=costs[a0]["normalized_no_cache_cost_usd"]/b0cost if b0cost else None
 eligible=[a0 for a0 in ("A1","A2","A3") if summary[a0]["delta_cases_vs_b0"]>=3];winner=max(eligible,key=lambda x:(summary[x]["correct"],-costs[x]["normalized_no_cache_cost_usd"],-costs[x]["latency_seconds"]["median"],{"A1":3,"A2":2,"A3":1}[x])) if eligible else None
 result={"status":"SKILLPILOT_PHASE_4C_PASS" if winner else "SKILLPILOT_PHASE_4C_NO_GO","summary":summary,"winner":winner,"eligibility":{a0:a0 in eligible for a0 in ("A1","A2","A3")},"factorial_effects":factor};atomic(OUT/"phase4c-design-results.json",result);atomic(OUT/"phase4c-paired-analysis.json",pairs);atomic(OUT/"phase4c-cost-latency-report.json",costs);atomic(OUT/"phase4c-consensus-report.json",consensus);print(json.dumps(result))
if __name__=="__main__":main()
