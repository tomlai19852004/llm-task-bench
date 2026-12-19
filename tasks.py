"""Task definitions. All checks are automatic. No model judges another model."""
import json, re, subprocess, tempfile, os, datetime, itertools

def extract_code(text):
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", text or "", re.S)
    if blocks:
        return max(blocks, key=len)
    return text or ""

def final_answer(text):
    m = re.findall(r"ANSWER:\s*(.+)", text or "")
    return m[-1].strip().strip("*").strip() if m else None

def run_tests(code, tests, timeout=20):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "t.py")
        with open(p, "w") as f:
            f.write(code + "\n\n" + tests + "\nprint('ALL_TESTS_PASSED')\n")
        try:
            r = subprocess.run(["python3", p], capture_output=True, text=True, timeout=timeout, cwd=d)
        except subprocess.TimeoutExpired:
            return False, "timeout"
        ok = r.returncode == 0 and "ALL_TESTS_PASSED" in r.stdout
        return ok, (r.stderr or r.stdout)[-400:]

CODE_SUFFIX = "\n\nReturn only the complete Python code in one ```python block. Standard library only. No prints, no input()."

CODING = [
 dict(id="code_parse_duration", prompt="Write a Python function parse_duration(s: str) -> int that converts a duration string like '1h30m', '45s', '2d4h', '1h0m5s' into total seconds. Units: d (days), h (hours), m (minutes), s (seconds). Units appear at most once each and always in the order d,h,m,s. Whitespace between parts is allowed ('1h 30m'). Raise ValueError for an empty string, unknown units, wrong order, repeated units, or missing numbers." + CODE_SUFFIX,
  tests="""
assert parse_duration('1h30m')==5400
assert parse_duration('45s')==45
assert parse_duration('2d4h')==187200
assert parse_duration('1h0m5s')==3605
assert parse_duration('1h 30m')==5400
assert parse_duration('0s')==0
assert parse_duration('100m')==6000
for bad in ['', '5x', '30m1h', '1h1h', 'h', '1.5h', '   ']:
    try:
        parse_duration(bad); raise AssertionError('no error for '+repr(bad))
    except ValueError: pass
"""),
 dict(id="code_merge_intervals", prompt="Write a Python function merge_intervals(intervals: list[list[int]]) -> list[list[int]] that merges overlapping closed intervals and returns them sorted by start. Intervals that touch (like [1,3] and [3,5]) merge. Intervals may come unsorted, and some may have start > end; treat those as [end, start]. Do not modify the input list." + CODE_SUFFIX,
  tests="""
assert merge_intervals([])==[]
assert merge_intervals([[1,3],[2,6],[8,10],[15,18]])==[[1,6],[8,10],[15,18]]
assert merge_intervals([[1,3],[3,5]])==[[1,5]]
assert merge_intervals([[5,1],[6,8]])==[[1,5],[6,8]]
assert merge_intervals([[8,10],[1,4],[2,3]])==[[1,4],[8,10]]
assert merge_intervals([[1,10],[2,3],[4,5]])==[[1,10]]
x=[[3,1],[2,2]]; merge_intervals(x); assert x==[[3,1],[2,2]]
assert merge_intervals([[-5,-1],[-2,0],[1,1]])==[[-5,0],[1,1]]
"""),
 dict(id="code_lru_cache", prompt="Write a Python class LRUCache with __init__(self, capacity: int), get(self, key) -> value or -1 if missing, and put(self, key, value). When over capacity, evict the least recently used key. Both get (on a hit) and put count as use. put on an existing key updates the value and marks it used. capacity 0 means nothing is ever stored. get and put must be O(1) on average." + CODE_SUFFIX,
  tests="""
c=LRUCache(2); c.put(1,1); c.put(2,2); assert c.get(1)==1; c.put(3,3); assert c.get(2)==-1; c.put(4,4)
assert c.get(1)==-1 and c.get(3)==3 and c.get(4)==4
c=LRUCache(2); c.put(1,1); c.put(2,2); c.put(1,10); c.put(3,3); assert c.get(1)==10 and c.get(2)==-1
c=LRUCache(0); c.put(1,1); assert c.get(1)==-1
c=LRUCache(1); c.put('a',1); c.put('b',2); assert c.get('a')==-1 and c.get('b')==2
import time
c=LRUCache(1000); t=time.time()
for i in range(200000): c.put(i,i); c.get(i-500)
assert time.time()-t<5
"""),
 dict(id="code_top_words", prompt="Write a Python function top_k_words(text: str, k: int) -> list[tuple[str, int]]. Lowercase the text. A word is a maximal run of letters a-z (so \"don't\" is two words: 'don' and 't'; digits and accented letters are separators). Return the k most frequent words as (word, count) pairs, sorted by count descending, then word ascending. If there are fewer than k distinct words, return all of them. k <= 0 returns []." + CODE_SUFFIX,
  tests="""
assert top_k_words('the cat the dog THE cat', 2)==[('the',3),('cat',2)]
assert top_k_words('b a c b a c', 3)==[('a',2),('b',2),('c',2)]
assert top_k_words("don't stop", 5)==[('don',1),('stop',1),('t',1)]
assert top_k_words('abc123abc café', 10)==[('abc',2),('caf',1)]
assert top_k_words('', 3)==[]
assert top_k_words('a a b', 0)==[]
assert top_k_words('x y z', 10)==[('x',1),('y',1),('z',1)]
"""),
 dict(id="code_eval_rpn", prompt="Write a Python function eval_rpn(tokens: list[str]) -> int that evaluates an expression in Reverse Polish Notation. Operators: + - * / and also ^ (power, integer exponent >= 0). Division is integer division that truncates toward zero (so 7 / -2 == -3). Operands can be negative numbers written like '-4'. Raise ValueError if the expression is malformed (too few operands, leftover operands, unknown token, or empty input) and ZeroDivisionError for division by zero." + CODE_SUFFIX,
  tests="""
assert eval_rpn(['2','1','+','3','*'])==9
assert eval_rpn(['4','13','5','/','+'])==6
assert eval_rpn(['7','-2','/'])==-3
assert eval_rpn(['-7','2','/'])==-3
assert eval_rpn(['2','10','^'])==1024
assert eval_rpn(['-4'])==-4
assert eval_rpn(['3','-4','-'])==7
for bad in [[], ['+'], ['1','2'], ['1','x','+'], ['1','+']]:
    try: eval_rpn(bad); raise AssertionError('no error '+repr(bad))
    except ValueError: pass
try: eval_rpn(['1','0','/']); raise AssertionError('no zde')
except ZeroDivisionError: pass
"""),
 dict(id="code_semver_sort", prompt="Write a Python function semver_sort(versions: list[str]) -> list[str] that sorts version strings ascending by Semantic Versioning 2.0.0 precedence. Format: MAJOR.MINOR.PATCH, optional '-prerelease' (dot-separated identifiers), optional '+build'. Build metadata is ignored for precedence. Prerelease rules: a version with a prerelease is lower than the same version without one; compare identifiers left to right; numeric identifiers compare numerically and are lower than alphanumeric ones; alphanumeric compare in ASCII order; a shorter set of identifiers is lower if all preceding ones are equal. Versions with equal precedence keep their input order (stable sort)." + CODE_SUFFIX,
  tests="""
v=['1.0.0','1.0.0-alpha','1.0.0-alpha.1','1.0.0-beta.11','1.0.0-beta.2','1.0.0-rc.1','1.0.0-alpha.beta','1.0.0-beta']
assert semver_sort(v)==['1.0.0-alpha','1.0.0-alpha.1','1.0.0-alpha.beta','1.0.0-beta','1.0.0-beta.2','1.0.0-beta.11','1.0.0-rc.1','1.0.0']
assert semver_sort(['10.0.0','9.0.0','1.10.0','1.2.0'])==['1.2.0','1.10.0','9.0.0','10.0.0']
assert semver_sort(['1.0.0+b2','1.0.0+b1','1.0.0'])==['1.0.0+b2','1.0.0+b1','1.0.0']
assert semver_sort(['1.0.0-1','1.0.0-a','1.0.0-10','1.0.0-2'])==['1.0.0-1','1.0.0-2','1.0.0-10','1.0.0-a']
assert semver_sort(['1.0.0-B','1.0.0-a'])==['1.0.0-B','1.0.0-a']
"""),
]
for t in CODING: t["category"] = "coding"

# ---------- agent / tool-calling tasks ----------
def fn(name, desc, props, req):
    return {"type":"function","function":{"name":name,"description":desc,"parameters":{"type":"object","properties":props,"required":req}}}
S = {"type":"string"}
AGENT_SUFFIX = "\n\nUse the tools. Do not guess data you can look up. When you are done, end your reply with one line: ANSWER: <answer>"

def sim_orders(name, a):
    if name=="lookup_customer":
        return {"customer_id":"C-7731","name":"Jane Tan"} if a.get("email","").lower()=="jane@example.com" else {"error":"no customer with that email"}
    if name=="list_orders":
        if a.get("customer_id")!="C-7731": return {"error":"unknown customer_id"}
        return {"orders":[{"order_id":"O-1001","placed":"2026-11-02"},{"order_id":"O-1188","placed":"2026-12-09"},{"order_id":"O-1042","placed":"2026-11-20"}]}
    if name=="get_order_status":
        d={"O-1001":("delivered","SG77120001"),"O-1188":("shipped","SG77129944"),"O-1042":("delivered","SG77125510")}
        o=a.get("order_id")
        return {"order_id":o,"status":d[o][0],"tracking":d[o][1]} if o in d else {"error":"unknown order_id"}
    return {"error":"unknown tool"}
def chk_orders(calls, ans):
    names=[c[0] for c in calls]
    try:
        i1=names.index("lookup_customer"); i2=names.index("list_orders")
        i3=max(i for i,c in enumerate(calls) if c[0]=="get_order_status" and c[1].get("order_id")=="O-1188")
    except ValueError: return False, "missing required call"
    if not (i1<i2<i3): return False, "wrong order"
    return (ans is not None and "SG77129944" in ans), "answer"

def sim_fx(name,a):
    if name=="get_product_price":
        return {"sku":"X-200","price_usd":129.99,"currency":"USD"} if a.get("sku","").upper()=="X-200" else {"error":"unknown sku"}
    if name=="get_exchange_rate":
        if a.get("from","").upper()=="USD" and a.get("to","").upper()=="SGD": return {"from":"USD","to":"SGD","rate":1.3462}
        if a.get("from","").upper()=="SGD" and a.get("to","").upper()=="USD": return {"from":"SGD","to":"USD","rate":0.7428}
        return {"error":"pair not supported"}
    if name=="get_discount":
        return {"sku":a.get("sku"),"bulk_discount_pct":10,"min_qty":3}
    return {"error":"unknown tool"}
def chk_fx(calls, ans):
    names=[c[0] for c in calls]
    if not all(n in names for n in ["get_product_price","get_exchange_rate","get_discount"]): return False,"missing call"
    # 3*129.99=389.97, -10% = 350.973, *1.3462 = 472.4798... -> 472.48
    return (ans is not None and re.search(r"472\.48(?!\d)", ans.replace(",","")) is not None), "answer"

def sim_cal(name,a):
    if name=="get_busy_slots":
        p=a.get("person","").lower(); d=a.get("date")
        if d!="2026-12-18": return {"person":p,"date":d,"busy":[]}
        busy={"tom":[["09:00","11:30"],["13:00","14:00"],["15:30","17:00"]],
              "mei":[["10:00","12:00"],["14:30","15:00"],["16:00","18:00"]]}
        return {"person":p,"date":d,"busy":busy.get(p,[])} if p in busy else {"error":"unknown person"}
    if name=="create_event":
        return {"ok":True,"event_id":"EV-552"}
    return {"error":"unknown tool"}
def chk_cal(calls, ans):
    # working hours 09:00-18:00; both free 30 min: Tom free 11:30-13:00, 14:00-15:30, 17:00-18:00 ; Mei free 09-10,12-14:30,15-16
    # earliest common 30-min slot: 12:00-12:30
    ev=[c for c in calls if c[0]=="create_event"]
    gb=[c[1].get("person","").lower() for c in calls if c[0]=="get_busy_slots"]
    if "tom" not in gb or "mei" not in gb: return False,"did not check both calendars"
    if len(ev)!=1: return False,f"create_event called {len(ev)} times"
    e=ev[0][1]
    ok = str(e.get("start","")).startswith("2026-12-18T12:00") and str(e.get("end","")).startswith("2026-12-18T12:30")
    att=[x.lower() for x in e.get("attendees",[])] if isinstance(e.get("attendees"),list) else []
    ok = ok and "tom" in att and "mei" in att
    first_create=[i for i,c in enumerate(calls) if c[0]=="create_event"][0]
    last_busy=max(i for i,c in enumerate(calls) if c[0]=="get_busy_slots")
    return ok and last_busy<first_create, "event args"

DOCS={"D1":"Monthly plans: refunds within 14 days of purchase. Annual plans: see the Annual Billing Policy (doc D7).",
      "D7":"Annual Billing Policy v3 (effective 2026-10-01). Annual plans can be refunded within 45 days of purchase. Before 2026-10-01 the window was 30 days.",
      "D3":"Shipping policy: hardware ships in 3-5 business days."}
def sim_docs(name,a):
    if name=="search_docs":
        q=a.get("query","").lower()
        hits=[]
        if "refund" in q or "annual" in q or "billing" in q: hits=[{"id":"D1","title":"Refund policy overview"},{"id":"D7","title":"Annual Billing Policy"}]
        elif "ship" in q: hits=[{"id":"D3","title":"Shipping"}]
        return {"results":hits}
    if name=="read_doc":
        d=a.get("doc_id"); return {"id":d,"text":DOCS[d]} if d in DOCS else {"error":"not found"}
    return {"error":"unknown tool"}
def chk_docs(calls, ans):
    reads=[c[1].get("doc_id") for c in calls if c[0]=="read_doc"]
    if "search_docs" not in [c[0] for c in calls]: return False,"no search"
    if "D7" not in reads: return False,"did not read D7"
    return (ans is not None and re.search(r"\b45\b", ans) is not None and not re.search(r"\b30\b", ans)), "answer"

def sim_stock(name,a):
    t=a.get("ticker","").upper()
    if name=="get_stock_price":
        if t=="ACME.HK": return {"ticker":"ACME.HK","price":48.20,"currency":"HKD"}
        return {"error":f"unknown ticker '{t}'. Did you mean 'ACME.HK'?"}
    if name=="get_moving_average":
        if t!="ACME.HK": return {"error":f"unknown ticker '{t}'"}
        d=int(a.get("days",0))
        m={20:49.10,50:46.75,200:41.30}
        return {"ticker":t,"days":d,"average":m[d]} if d in m else {"error":"days must be 20, 50 or 200"}
    return {"error":"unknown tool"}
def chk_stock(calls, ans):
    ok_price=any(c[0]=="get_stock_price" and c[1].get("ticker","").upper()=="ACME.HK" for c in calls)
    ok_ma=any(c[0]=="get_moving_average" and c[1].get("ticker","").upper()=="ACME.HK" and int(c[1].get("days",0) or 0)==50 for c in calls)
    if not (ok_price and ok_ma): return False,"missing correct calls"
    if ans is None: return False,"no answer"
    a=ans.lower()
    return ("48.2" in a and re.search(r"\byes\b", a) is not None and not re.search(r"\bno\b", a)), "answer"

AGENT = [
 dict(id="agent_order_tracking", prompt="What is the tracking number for the most recent order placed by jane@example.com?"+AGENT_SUFFIX,
      tools=[fn("lookup_customer","Find a customer by email.",{"email":S},["email"]),
             fn("list_orders","List a customer's orders with order dates.",{"customer_id":S},["customer_id"]),
             fn("get_order_status","Get status and tracking number for one order.",{"order_id":S},["order_id"])],
      sim=sim_orders, check=chk_orders),
 dict(id="agent_price_fx", prompt="How much do 3 units of SKU X-200 cost in SGD after any bulk discount? Apply the discount in USD, then convert. Round only the final number to 2 decimal places. Give just the number in the ANSWER line."+AGENT_SUFFIX,
      tools=[fn("get_product_price","Get unit price in USD for a SKU.",{"sku":S},["sku"]),
             fn("get_discount","Get bulk discount rules for a SKU.",{"sku":S},["sku"]),
             fn("get_exchange_rate","Get the FX rate. Multiply an amount in 'from' by rate to get 'to'.",{"from":S,"to":S},["from","to"])],
      sim=sim_fx, check=chk_fx),
 dict(id="agent_calendar", prompt="Book a 30-minute meeting titled 'Content sync' for Tom and Mei on 2026-12-18 at the earliest time both are free. Working hours are 09:00-18:00. Use ISO times without timezone, like 2026-12-18T09:00, and attendees ['tom','mei']."+AGENT_SUFFIX,
      tools=[fn("get_busy_slots","Get busy time ranges (HH:MM, end exclusive) for a person on a date.",{"person":S,"date":S},["person","date"]),
             fn("create_event","Create a calendar event.",{"title":S,"start":S,"end":S,"attendees":{"type":"array","items":S}},["title","start","end","attendees"])],
      sim=sim_cal, check=chk_cal),
 dict(id="agent_docs_lookup", prompt="Using our internal docs, what is the current refund window, in days, for annual plans?"+AGENT_SUFFIX,
      tools=[fn("search_docs","Search internal docs. Returns doc ids and titles.",{"query":S},["query"]),
             fn("read_doc","Read the full text of a doc by id.",{"doc_id":S},["doc_id"])],
      sim=sim_docs, check=chk_docs),
 dict(id="agent_stock_recover", prompt="What is ACME's current share price (ticker ACME), and is it above its 50-day moving average? In the ANSWER line give the price and yes or no."+AGENT_SUFFIX,
      tools=[fn("get_stock_price","Get the latest price for a ticker.",{"ticker":S},["ticker"]),
             fn("get_moving_average","Get the N-day moving average for a ticker.",{"ticker":S,"days":{"type":"integer"}},["ticker","days"])],
      sim=sim_stock, check=chk_stock),
]
for t in AGENT: t["category"]="agent"

# ---------- reasoning / data tasks with exact answers ----------
import random
rng=random.Random(1216)
regions=["APAC","EMEA","AMER"]
rows=[]
for i in range(30):
    m=rng.randint(1,12); d=rng.randint(1,28)
    rows.append((f"2026-{m:02d}-{d:02d}", rng.choice(regions), rng.randint(1,9), round(rng.uniform(5,200),2)))
csv="date,region,units,unit_price\n"+"\n".join(f"{a},{b},{c},{e}" for a,b,c,e in rows)
q3=round(sum(u*p for (dt,r,u,p) in rows if r=="APAC" and 7<=int(dt[5:7])<=9),2)

def digitsum_count(n,target): return sum(1 for i in range(1,n+1) if sum(map(int,str(i)))==target)
DS=digitsum_count(10000,20)

day=(datetime.date(2026,12,16)+datetime.timedelta(days=1000))
WD=day.strftime("%A")+" "+day.isoformat()

# seating puzzle, verified unique by brute force
people=["Ava","Ben","Chen","Dev","Eli"]
def ok(s):
    pos={p:i+1 for i,p in enumerate(s)}
    return (abs(pos["Ava"]-pos["Ben"])==1 and pos["Chen"] in (1,5) and pos["Dev"]>pos["Eli"]
            and pos["Ava"]!=3 and abs(pos["Chen"]-pos["Eli"])>1 and pos["Ben"]%2==0 and pos["Dev"]!=5)
sols=[s for s in itertools.permutations(people) if ok(s)]
assert len(sols)==1, sols
SEAT=" ".join(sols[0])

RS = "\n\nThink it through, then end with one line: ANSWER: <answer>"
REASONING = [
 dict(id="reason_csv_revenue", prompt="Here is a CSV of sales:\n\n"+csv+"\n\nWhat is the total revenue (units * unit_price) for region APAC in Q3 2026 (July 1 to September 30)? Give the number rounded to 2 decimals, no currency sign."+RS,
      expected=f"{q3:.2f}", kind="number"),
 dict(id="reason_digit_sum", prompt="How many integers from 1 to 10000 inclusive have a digit sum of exactly 20? Give just the integer."+RS, expected=str(DS), kind="number"),
 dict(id="reason_date_math", prompt="What date is exactly 1000 days after 2026-12-16, and what weekday is it? Answer in the form 'Weekday YYYY-MM-DD'."+RS, expected=WD, kind="text"),
 dict(id="reason_seating", prompt="Five people, Ava, Ben, Chen, Dev and Eli, sit in seats 1 to 5 in a row. Rules: Ava sits next to Ben. Chen sits at one end. Dev sits in a higher-numbered seat than Eli. Ava is not in seat 3. Chen and Eli are not next to each other. Ben is in an even-numbered seat. Dev is not in seat 5. List who sits in seats 1 to 5, in order, separated by single spaces."+RS, expected=SEAT, kind="text"),
]
for t in REASONING: t["category"]="reasoning"

def check_reasoning(t, text):
    a=final_answer(text)
    if a is None: return False, "no ANSWER line"
    if t["kind"]=="number":
        nums=re.findall(r"-?\d[\d,]*\.?\d*", a)
        if not nums: return False, "no number"
        try: v=float(nums[0].replace(",",""))
        except: return False,"parse"
        return abs(v-float(t["expected"]))<0.005, f"got {a}"
    norm=lambda s: re.sub(r"[^a-z0-9 -]","",s.lower()).split()
    return norm(a)==norm(t["expected"]), f"got {a}"

ALL = CODING + AGENT + REASONING
if __name__=="__main__":
    print(len(ALL), q3, DS, WD, SEAT)
