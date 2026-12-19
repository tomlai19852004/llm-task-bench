import tasks as T, re
REF={
"code_parse_duration": r'''
import re
def parse_duration(s):
    if not s or not s.strip(): raise ValueError
    m=re.fullmatch(r"\s*(?:(\d+)d)?\s*(?:(\d+)h)?\s*(?:(\d+)m)?\s*(?:(\d+)s)?\s*", s)
    if not m or not any(m.groups()): raise ValueError
    d,h,mi,se=[int(x) if x else 0 for x in m.groups()]
    return d*86400+h*3600+mi*60+se
''',
"code_merge_intervals": r'''
def merge_intervals(iv):
    a=sorted([sorted(x) for x in iv]); out=[]
    for s,e in a:
        if out and s<=out[-1][1]: out[-1][1]=max(out[-1][1],e)
        else: out.append([s,e])
    return out
''',
"code_lru_cache": r'''
from collections import OrderedDict
class LRUCache:
    def __init__(self,c): self.c=c; self.d=OrderedDict()
    def get(self,k):
        if k not in self.d: return -1
        self.d.move_to_end(k); return self.d[k]
    def put(self,k,v):
        if self.c<=0: return
        self.d[k]=v; self.d.move_to_end(k)
        if len(self.d)>self.c: self.d.popitem(last=False)
''',
"code_top_words": r'''
import re
from collections import Counter
def top_k_words(text,k):
    if k<=0: return []
    c=Counter(re.findall(r"[a-z]+",text.lower()))
    return sorted(c.items(), key=lambda x:(-x[1],x[0]))[:k]
''',
"code_eval_rpn": r'''
def eval_rpn(tokens):
    if not tokens: raise ValueError
    st=[]
    for t in tokens:
        if t in "+-*/^" and len(t)==1:
            if len(st)<2: raise ValueError
            b=st.pop(); a=st.pop()
            if t=="+": st.append(a+b)
            elif t=="-": st.append(a-b)
            elif t=="*": st.append(a*b)
            elif t=="^": st.append(a**b)
            else:
                if b==0: raise ZeroDivisionError
                q=abs(a)//abs(b); st.append(q if (a>=0)==(b>=0) else -q)
        else:
            try: st.append(int(t))
            except ValueError: raise ValueError
    if len(st)!=1: raise ValueError
    return st[0]
''',
"code_semver_sort": r'''
def semver_sort(vs):
    def key(v):
        v=v.split("+")[0]; core,_,pre=v.partition("-")
        nums=tuple(int(x) for x in core.split("."))
        if not pre: return (nums,1,())
        ids=tuple((0,int(x),"") if x.isdigit() else (1,0,x) for x in pre.split("."))
        return (nums,0,ids)
    return sorted(vs,key=key)
''',
}
for t in T.CODING:
    print(t["id"], T.run_tests(REF[t["id"]], t["tests"]))
print("orders", T.chk_orders([["lookup_customer",{"email":"jane@example.com"}],["list_orders",{"customer_id":"C-7731"}],["get_order_status",{"order_id":"O-1188"}]],"SG77129944"))
print("fx", T.chk_fx([["get_product_price",{}],["get_discount",{}],["get_exchange_rate",{}]],"472.48"), round(3*129.99*0.9*1.3462,4))
print("cal", T.chk_cal([["get_busy_slots",{"person":"tom"}],["get_busy_slots",{"person":"mei"}],["create_event",{"start":"2026-12-18T12:00","end":"2026-12-18T12:30","attendees":["tom","mei"]}]],"done"))
print("docs", T.chk_docs([["search_docs",{}],["read_doc",{"doc_id":"D7"}]],"45 days"))
print("stock", T.chk_stock([["get_stock_price",{"ticker":"ACME.HK"}],["get_moving_average",{"ticker":"ACME.HK","days":50}]],"48.20 HKD, yes"))
for t in T.REASONING: print(t["id"], T.check_reasoning(t,"blah\nANSWER: "+t["expected"]))
