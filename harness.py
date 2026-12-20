"""Benchmark harness. Usage: python3 harness.py <out.jsonl> <model1,model2,...> [runs] [task_ids]"""
import json, os, sys, time, threading, urllib.request, urllib.error, statistics
from concurrent.futures import ThreadPoolExecutor
import tasks as T

API="https://openrouter.ai/api/v1/chat/completions"
KEY=os.environ["OPENROUTER_API_KEY"]
SETTINGS=dict(temperature=0, max_tokens=8000, reasoning={"effort":"low"})
SYSTEM="You are a careful assistant. Follow the output format exactly."
CAP=float(os.environ.get("SPEND_CAP","8.5"))
MAX_TURNS=8
lock=threading.Lock()
spend={"usd":0.0}
outf=None

def call(model, messages, tools=None):
    body=dict(model=model, messages=messages, usage={"include":True}, **SETTINGS)
    if tools: body["tools"]=tools
    data=json.dumps(body).encode()
    last=None
    for attempt in range(4):
        req=urllib.request.Request(API, data=data, headers={"Authorization":"Bearer "+KEY,"Content-Type":"application/json","X-Title":"tomlai-bench"})
        t0=time.time()
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                resp=json.loads(r.read())
            dt=time.time()-t0
            if "error" in resp and not resp.get("choices"):
                last={"error":resp["error"],"attempt":attempt}
                time.sleep(5*(attempt+1)); continue
            return resp, dt, attempt, None
        except urllib.error.HTTPError as e:
            msg=e.read().decode()[:300]
            last={"http":e.code,"msg":msg,"attempt":attempt}
            if e.code in (429,500,502,503,504,408): time.sleep(5*(attempt+1)*(3 if e.code==429 else 1)); continue
            return None, time.time()-t0, attempt, last
        except Exception as e:
            last={"exc":repr(e)[:200],"attempt":attempt}
            time.sleep(5*(attempt+1))
    return None, 0, 4, last

def rec_request(log, model, resp, dt, retries, err):
    u=(resp or {}).get("usage") or {}
    cost=u.get("cost") or 0.0
    with lock: spend["usd"]+=cost
    ctd=u.get("completion_tokens_details") or {}
    ptd=u.get("prompt_tokens_details") or {}
    log.append(dict(latency=dt, retries=retries, error=err, served_model=(resp or {}).get("model"), provider=(resp or {}).get("provider"),
        prompt_tokens=u.get("prompt_tokens",0), completion_tokens=u.get("completion_tokens",0), reasoning_tokens=ctd.get("reasoning_tokens",0) or 0,
        cached_tokens=ptd.get("cached_tokens",0) or 0, cache_write_tokens=ptd.get("cache_write_tokens",0) or 0,
        cost=cost, finish=((resp or {}).get("choices") or [{}])[0].get("finish_reason")))

def run_task(model, t, run):
    reqs=[]; detail={}
    msgs=[{"role":"system","content":SYSTEM},{"role":"user","content":t["prompt"]}]
    passed=False; note=""
    if t["category"] in ("coding","reasoning"):
        resp,dt,rt,err=call(model,msgs); rec_request(reqs,model,resp,dt,rt,err)
        text=(resp["choices"][0]["message"].get("content") or "") if resp else ""
        if t["category"]=="coding":
            code=T.extract_code(text)
            detail["code"]=code
            if resp: passed,note=T.run_tests(code, t["tests"])
            else: note="request failed"
        else:
            if resp: passed,note=T.check_reasoning(t,text)
            else: note="request failed"
        detail["final_text"]=text
    else:
        calls=[]; text=""; failed=False
        for turn in range(MAX_TURNS):
            resp,dt,rt,err=call(model,msgs,t["tools"]); rec_request(reqs,model,resp,dt,rt,err)
            if not resp: failed=True; break
            m=resp["choices"][0]["message"]
            tc=m.get("tool_calls") or []
            am={"role":"assistant","content":m.get("content") or ""}
            if tc: am["tool_calls"]=tc
            if m.get("reasoning_details"): am["reasoning_details"]=m["reasoning_details"]
            msgs.append(am)
            if not tc:
                text=m.get("content") or ""; break
            for c in tc:
                nm=c["function"]["name"]
                try: args=json.loads(c["function"].get("arguments") or "{}")
                except Exception: args={"_raw":c["function"].get("arguments")}
                calls.append([nm,args])
                res=t["sim"](nm,args)
                msgs.append({"role":"tool","tool_call_id":c["id"],"content":json.dumps(res)})
        else:
            note="hit max turns"
        if failed: note="request failed"
        elif not note:
            passed,note=t["check"](calls, T.final_answer(text))
        detail["calls"]=calls; detail["final_text"]=text; detail["turns"]=len(reqs)
    row=dict(model=model, task=t["id"], category=t["category"], run=run, passed=bool(passed), note=str(note),
             requests=reqs, task_cost=sum(r["cost"] for r in reqs), ts=time.time(), **detail)
    with lock:
        outf.write(json.dumps(row)+"\n"); outf.flush()
        print("%-36s %-24s r%d %s USD%.4f total=USD%.3f %s" % (model, t['id'], run, 'PASS' if passed else 'FAIL', row['task_cost'], spend['usd'], '' if passed else row['note'][:80]), flush=True)
    return row

def main():
    global outf
    out=sys.argv[1]; models=sys.argv[2].split(","); runs=int(sys.argv[3]) if len(sys.argv)>3 else 2
    ids=sys.argv[4].split(",") if len(sys.argv)>4 else None
    todo=[(m,t,r) for r in range(1,runs+1) for t in T.ALL if (ids is None or t["id"] in ids) for m in models]
    outf=open(out,"a")
    def guarded(x):
        if spend["usd"]>=CAP:
            print("SPEND CAP HIT, skipping",x[0],x[1]["id"],flush=True); return None
        try: return run_task(*x)
        except Exception as e:
            print("TASK EXC",x[0],x[1]["id"],repr(e)[:200],flush=True)
            with lock: outf.write(json.dumps(dict(model=x[0],task=x[1]["id"],category=x[1]["category"],run=x[2],passed=False,note="harness exception: "+repr(e)[:200],requests=[],task_cost=0))+"\n"); outf.flush()
    with ThreadPoolExecutor(int(os.environ.get("WORKERS","8"))) as ex:
        list(ex.map(guarded,todo))
    print("DONE spend=%.4f"%spend["usd"])
if __name__=="__main__": main()
