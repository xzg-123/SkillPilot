import json, statistics, math
from pathlib import Path
R=Path(__file__).resolve().parent.parent; O=R/'phase1h-r2'/'formal-run'
def jl(p): return [json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x]
def dump(p,x): p.write_text(json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf8')
inf=jl(O/'phase-1h-r2-formal-treatment-inference.jsonl'); tel=jl(O/'phase-1h-r2-formal-treatment-telemetry.jsonl'); ev=json.loads((O/'official-evaluation-summary.json').read_text(encoding='utf8'))['details']
base=jl(R/'phase1c'/'artifacts'/'analysis-input'/'development-baseline-case-records.jsonl')
assert len(inf)==len(tel)==len(ev)==len(base)==80
assert [x['instance_id'] for x in inf]==[x['instance_id'] for x in ev]
(O/'phase-1h-r2-formal-treatment-evaluation.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in ev),encoding='utf8')
bm={x['instance_id']:x for x in base}; paired=[]
for e,t in zip(ev,tel):
 b=bm[e['instance_id']]; paired.append({'instance_id':e['instance_id'],'baseline_correct':b['correct'],'treatment_correct':e['correct'],'baseline_finish_reason':b['finish_reason'],'treatment_finish_reason':t['finish_reason'],'baseline_truncated':b['finish_reason']=='length','treatment_truncated':t['finish_reason']=='length'})
(O/'phase-1h-r2-formal-paired-comparison.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in paired),encoding='utf8')
def n(k): return sum((x.get(k) or 0) for x in tel)
lat=sorted(x['upstream_latency_ms'] for x in tel); total=n('total_tokens'); actual=sum(x.get('estimated_cost_usd') or 0 for x in tel); norm=(n('prompt_tokens')*.14+n('completion_tokens')*.28)/1e6
fp=sum(not p['baseline_correct'] and p['treatment_correct'] for p in paired); pf=sum(p['baseline_correct'] and not p['treatment_correct'] for p in paired); bp=sum(p['baseline_correct'] and p['treatment_correct'] for p in paired); bf=sum(not p['baseline_correct'] and not p['treatment_correct'] for p in paired)
summary={'treatment_id':'T1_NON_THINKING_EXECUTION','development_n':80,'baseline_correct':61,'baseline_accuracy':.7625,'treatment_correct':sum(x['correct'] for x in ev),'treatment_accuracy':sum(x['correct'] for x in ev)/80,'accuracy_absolute_case_delta':sum(x['correct'] for x in ev)-61,'accuracy_percentage_point_delta':(sum(x['correct'] for x in ev)/80-.7625)*100,'baseline_truncation_count':10,'treatment_truncation_count':sum(x['finish_reason']=='length' for x in tel),'paired_fail_to_pass':fp,'paired_pass_to_fail':pf,'paired_both_pass':bp,'paired_both_fail':bf,'latency':{'median_ms':statistics.median(lat),'p95_ms':lat[math.ceil(.95*80)-1],'mean_ms':statistics.mean(lat)},'tokens':{'prompt':n('prompt_tokens'),'cache_hit':n('prompt_cache_hit_tokens'),'cache_miss':n('prompt_cache_miss_tokens'),'completion':n('completion_tokens'),'total':total,'mean_total_per_case':total/80},'cost':{'actual_estimated_total_usd':actual,'actual_estimated_mean_usd':actual/80,'normalized_no_cache_total_usd':norm,'normalized_no_cache_mean_usd':norm/80},'reliability':{'valid_inference':80,'evaluated_cases':80,'upstream_deepseek_requests':80,'api_incidents':0,'sdk_retries':0,'manual_recovery':0,'missing':0,'duplicates':0},'heldout_reads':0,'reserve_reads':0,'decision_status':'SKILLPILOT_PHASE_1H_R2_NO_GO'}
dump(O/'phase-1h-r2-formal-treatment-summary.json',summary)
