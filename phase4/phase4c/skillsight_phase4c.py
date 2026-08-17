"""Frozen Phase 4C SkillSight preprocessing and Design40 retrieval runner."""
from __future__ import annotations
import argparse, hashlib, json, sys, time
from pathlib import Path
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "phase4" / "skillsight"))
sys.path.insert(0, str(ROOT / "SR-Agents" / "src"))
from upstream.text_model import load_or_build_text_model
from upstream.data import skill_text
from upstream.encoder import DenseEncoder
from upstream.retriever import SkillSightRetriever
from sragents.retrieve.bm25 import BM25Retriever

MODEL="Qwen/Qwen3-Embedding-0.6B"; CANDIDATE_K=300; LEXICAL_BETA=1.0; TOP_K=3; DOC_BATCHES=(4,2,1)
OUT=ROOT/"phase4"/"phase4c"; RET=OUT/"retrieval"; CACHE=RET/"skillsight-cache"; CORPUS=ROOT/"SR-Agents"/"data"/"bench"/"corpus"/"corpus.json"; INSTANCES=ROOT/"SR-Agents"/"data"/"bench"/"instances"/"theoremqa.json"

def atomic(path:Path, value:object)->None:
    path.parent.mkdir(parents=True,exist_ok=True); tmp=path.with_name(path.name+".tmp")
    tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n",encoding="utf-8"); tmp.replace(path)
def sha(path:Path)->str:return hashlib.sha256(path.read_bytes()).hexdigest()
def mem()->dict[str,float]:return {"allocated_mb":round(torch.cuda.memory_allocated()/2**20,2),"reserved_mb":round(torch.cuda.memory_reserved()/2**20,2),"peak_allocated_mb":round(torch.cuda.max_memory_allocated()/2**20,2),"peak_reserved_mb":round(torch.cuda.max_memory_reserved()/2**20,2)}
def corpus():
    rows=json.loads(CORPUS.read_text(encoding="utf-8")); return rows,[str(x["skill_id"]) for x in rows],[skill_text(x) for x in rows]
def design_ids()->list[str]:
    unused=json.loads((ROOT/"phase1a"/"unused-ids.json").read_text(encoding="utf-8")); ids=[str(x["instance_id"]) for x in unused]
    salt="skillpilot-phase4-architecture-v2::unused-v1::"; ordered=sorted(ids,key=lambda x:(hashlib.sha256((salt+x).encode()).hexdigest(),x)); chosen=ordered[:40]
    assert hashlib.sha256(("\n".join(chosen)+"\n").encode()).hexdigest()=="d9eb08b1b64547c5c5bf0302fa2a536af20128f6593fad80c4a4da2deaf19117"; return chosen
def object_at(data:bytes, marker:bytes)->dict:
    at=data.find(marker)
    if at<0: raise KeyError(marker.decode())
    start=data.rfind(b"{",0,at)
    if start<0: raise ValueError("object start missing")
    depth=0; quote=False; escaped=False
    for end in range(start,len(data)):
        b=data[end]
        if quote:
            if escaped: escaped=False
            elif b==92: escaped=True
            elif b==34: quote=False
            continue
        if b==34: quote=True
        elif b==123: depth+=1
        elif b==125:
            depth-=1
            if depth==0:
                return json.loads(data[start:end+1].decode("utf-8"))
    raise ValueError("object end missing")
def extract_design()->list[dict]:
    raw=INSTANCES.read_bytes(); result=[]
    for ident in design_ids():
        row=object_at(raw,b'"instance_id": "'+ident.encode()+b'"')
        if row.get("instance_id")!=ident: raise ValueError("ID extraction mismatch")
        result.append(row)
    atomic(OUT/"design40-instances.json",result)
    atomic(OUT/"design40-access-manifest.json",{"allowed_semantic_population":"Architecture Design40 only","count":len(result),"ids":design_ids(),"sha256":"d9eb08b1b64547c5c5bf0302fa2a536af20128f6593fad80c4a4da2deaf19117","source":"SR-Agents/data/bench/instances/theoremqa.json","other_instance_objects_decoded":0})
    return result
def encode_docs(encoder,texts):
    for batch in DOC_BATCHES:
        torch.cuda.empty_cache();torch.cuda.reset_peak_memory_stats();t=time.perf_counter()
        try:return encoder.encode(texts,batch_size=batch,show_progress=True),batch,time.perf_counter()-t,mem()
        except torch.cuda.OutOfMemoryError:
            torch.cuda.empty_cache()
    raise RuntimeError("PHASE_4C_BLOCKED_FULL_CORPUS_PREPROCESSING")
def preprocess():
    rows,ids,texts=corpus(); assert len(rows)==26262
    torch.cuda.empty_cache();torch.cuda.reset_peak_memory_stats(); started=time.perf_counter(); enc=DenseEncoder(MODEL,device="cuda:0",max_seq_length=4096)
    emb,batch,encode_s,usage=encode_docs(enc,texts); RET.mkdir(parents=True,exist_ok=True); np.save(RET/"skillsight-doc-embeddings.npy",emb)
    stats,basis=load_or_build_text_model(texts,emb,CACHE,"phase4c-full26262")
    report={"status":"PASS","corpus_count":len(rows),"embedding_model":MODEL,"embedding_dimension":int(emb.shape[1]),"doc_batch":batch,"document_encode_seconds":round(encode_s,3),"preprocessing_seconds":round(time.perf_counter()-started,3),"docs_per_second":round(len(rows)/encode_s,3),"candidate_k":CANDIDATE_K,"lexical_beta":LEXICAL_BETA,"top_k":TOP_K,"cache_dir":str(CACHE.relative_to(ROOT)),"doc_embeddings":str((RET/"skillsight-doc-embeddings.npy").relative_to(ROOT)),"doc_embeddings_sha256":sha(RET/"skillsight-doc-embeddings.npy"),"gpu_memory_mb":usage,"errors":[]}
    atomic(RET/"skillsight-preprocessing-report.json",report); print(json.dumps(report,ensure_ascii=False))
def retrieve():
    rows,ids,texts=corpus(); assert len(rows)==26262
    docs=np.load(RET/"skillsight-doc-embeddings.npy"); assert docs.shape[0]==26262
    design=extract_design(); queries=[str(x["question"]) for x in design]
    enc=DenseEncoder(MODEL,device="cuda:0",max_seq_length=4096); t=time.perf_counter(); qemb=enc.encode(queries,batch_size=2,show_progress=True)
    stats,basis=load_or_build_text_model(texts,docs,CACHE,"phase4c-full26262")
    retriever=SkillSightRetriever(texts,docs,ids,candidate_k=CANDIDATE_K,score_batch=2,cache_dir=CACHE,cache_tag="phase4c-full26262",prebuilt_text_model=(stats,basis),lexical_beta=LEXICAL_BETA)
    result=retriever.score(queries,qemb,final_k=TOP_K)["skillsight"]
    ss=[]
    for i,inst in enumerate(design): ss.append({"instance_id":inst["instance_id"],"retrieved":[{"skill_id":ids[int(j)],"score":float(s)} for j,s in zip(result.top_indices[i],result.top_scores[i])],"retrieval_seconds":float(result.search_seconds/len(design))})
    ssdoc={"metadata":{"retriever":"skillsight","corpus_size":26262,"top_k":3,"n_queries":40,"extra":{"candidate_k":300,"lexical_beta":1.0,"embedding_model":MODEL,"query_embedding_seconds":round(time.perf_counter()-t,3)}},"metrics":{},"results":ss}; atomic(RET/"skillsight-design40.json",ssdoc)
    bm=BM25Retriever(); bm.build_index(ids,texts); bt=time.perf_counter(); bmresults=bm.retrieve(queries,top_k=50)
    bmdoc={"metadata":{"retriever":"bm25","corpus_size":26262,"top_k":50,"n_queries":40,"extra":{"parameters":"official defaults; unmodified","retrieval_seconds":round(time.perf_counter()-bt,3)}},"metrics":{},"results":[{"instance_id":inst["instance_id"],"retrieved":[{"skill_id":sid,"score":score} for sid,score in ranks]} for inst,ranks in zip(design,bmresults)]}; atomic(RET/"bm25-design40.json",bmdoc)
    for path in (RET/"skillsight-design40.json",RET/"bm25-design40.json"): print(path.name,sha(path))
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("mode",choices=("preprocess","retrieve"));args=parser.parse_args(); preprocess() if args.mode=="preprocess" else retrieve()
