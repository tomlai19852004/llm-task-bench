import json, statistics, collections, sys, os

results_path = sys.argv[1] if len(sys.argv) > 1 else 'results.jsonl'
rows=[json.loads(l) for l in open(results_path) if l.strip()]
price={}
if os.path.exists('models.json'):
    models=json.load(open('models.json'))['data']; price={m['id']:(float(m['pricing']['prompt'])*1e6,float(m['pricing']['completion'])*1e6) for m in models}
order=[]
for r in rows:
    if r['model'] not in order: order.append(r['model'])
def pct(xs,p):
    xs=sorted(xs); 
    if not xs: return float('nan')
    k=(len(xs)-1)*p; f=int(k); c=min(f+1,len(xs)-1); return xs[f]+(xs[c]-xs[f])*(k-f)
out=[]
out.append("| Model | $/1M in / out | Pass (all) | Coding | Agent | Reasoning | Median latency | p90 latency | Output tok/s | Avg in / out tok per request (reasoning) | Avg cached / uncached in tok (% cached) | Cost per task | Cost per pass |")
out.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
summary={}
cache_rows=[]
any_cache_write=False
for m in order:
    R=[r for r in rows if r['model']==m]
    reqs=[q for r in R for q in r['requests'] if not q['error']]
    errs=[q for r in R for q in r['requests'] if q['error']]
    retries=sum(q['retries'] for r in R for q in r['requests'])
    cat=lambda c: (sum(r['passed'] for r in R if r['category']==c), sum(1 for r in R if r['category']==c))
    p=sum(r['passed'] for r in R); n=len(R)
    lat=[q['latency'] for q in reqs]
    tps=[q['completion_tokens']/q['latency'] for q in reqs if q['latency']>0 and q['completion_tokens']>0]
    cost=sum(r['task_cost'] for r in R)
    ai=statistics.mean(q['prompt_tokens'] for q in reqs); ao=statistics.mean(q['completion_tokens'] for q in reqs); ar=statistics.mean(q['reasoning_tokens'] for q in reqs)
    cached=[q.get('cached_tokens',0) or 0 for q in reqs]
    writes=[q.get('cache_write_tokens',0) or 0 for q in reqs]
    uncached=[max((q['prompt_tokens'] or 0)-(q.get('cached_tokens',0) or 0), 0) for q in reqs]
    ac=statistics.mean(cached); au=statistics.mean(uncached); aw=statistics.mean(writes)
    prompt_sum=sum(q['prompt_tokens'] or 0 for q in reqs); cached_sum=sum(cached); write_sum=sum(writes)
    cached_pct=(100*cached_sum/prompt_sum) if prompt_sum else 0.0
    if write_sum>0: any_cache_write=True
    lengths=sum(1 for q in reqs if q['finish']=='length')
    if m in price:
        pi,po=price[m]
        price_cell=f"{pi:g} / {po:g}"
    else:
        price_cell="n/a"
    c1,c2,c3=cat('coding'),cat('agent'),cat('reasoning')
    cache_cell=f"{ac:.0f} / {au:.0f} ({cached_pct:.0f}%)"
    out.append(f"| {m} | {price_cell} | {p}/{n} ({100*p/n:.0f}%) | {c1[0]}/{c1[1]} | {c2[0]}/{c2[1]} | {c3[0]}/{c3[1]} | {statistics.median(lat):.1f}s | {pct(lat,.9):.1f}s | {statistics.median(tps):.0f} | {ai:.0f} / {ao:.0f} ({ar:.0f}) | {cache_cell} | {cost/n*1000:.2f} m$ | {(cost/p*1000 if p else float('nan')):.2f} m$ |")
    cache_rows.append((m, ac, au, cached_pct, aw, write_sum))
    summary[m]=dict(pass_=p,n=n,cost=cost,requests=len(reqs),errors=len(errs),retries=retries,length_cutoffs=lengths,avg_cached_tokens=ac,avg_uncached_tokens=au,cached_pct=cached_pct,avg_cache_write_tokens=aw,cache_write_tokens=write_sum,providers=dict(collections.Counter(q['provider'] for q in reqs)))
print("\n".join(out))
print()
print("Cached vs uncached input tokens:")
if any_cache_write:
    print("| Model | Avg cached | Avg uncached | % cached | Avg cache write | Total cache write |")
    print("|---|---|---|---|---|---|")
    for m, ac, au, cached_pct, aw, write_sum in cache_rows:
        print(f"| {m} | {ac:.0f} | {au:.0f} | {cached_pct:.0f}% | {aw:.0f} | {write_sum} |")
else:
    print("| Model | Avg cached | Avg uncached | % cached |")
    print("|---|---|---|---|")
    for m, ac, au, cached_pct, aw, write_sum in cache_rows:
        print(f"| {m} | {ac:.0f} | {au:.0f} | {cached_pct:.0f}% |")
print()
for m,s in summary.items(): print(m, s)
print("\nTOTAL cost USD %.4f"%sum(s['cost'] for s in summary.values()))
print("\nFailures:")
for r in rows:
    if not r['passed']:
        fin=[q['finish'] for q in r['requests']]
        print(" ", r['model'], r['task'], 'r%d'%r['run'], '|', r['note'][:110].replace('\n',' '), '| finish:', fin[-1:] )
print("\nPer task pass counts:")
tasks=[]
for r in rows:
    if r['task'] not in tasks: tasks.append(r['task'])
print("task | "+" | ".join(m.split('/')[1] for m in order))
for t in tasks:
    print(t, "|", " | ".join(str(sum(r['passed'] for r in rows if r['model']==m and r['task']==t)) for m in order))
