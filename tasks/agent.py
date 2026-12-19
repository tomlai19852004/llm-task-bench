"""Agent / tool-calling tasks. Tool results are simulated locally."""
import re

from tasks.helpers import fn

STRING = {"type": "string"}
AGENT_SUFFIX = (
    "\n\nUse the tools. Do not guess data you can look up. "
    "When you are done, end your reply with one line: ANSWER: <answer>"
)


# --- order tracking ---------------------------------------------------------

def sim_orders(name, args):
    """Simulated customer, order, and tracking lookups."""
    if name == "lookup_customer":
        email = args.get("email", "").lower()
        if email == "jane@example.com":
            return {"customer_id": "C-7731", "name": "Jane Tan"}
        return {"error": "no customer with that email"}
    if name == "list_orders":
        if args.get("customer_id") != "C-7731":
            return {"error": "unknown customer_id"}
        return {
            "orders": [
                {"order_id": "O-1001", "placed": "2026-11-02"},
                {"order_id": "O-1188", "placed": "2026-12-09"},
                {"order_id": "O-1042", "placed": "2026-11-20"},
            ]
        }
    if name == "get_order_status":
        statuses = {
            "O-1001": ("delivered", "SG77120001"),
            "O-1188": ("shipped", "SG77129944"),
            "O-1042": ("delivered", "SG77125510"),
        }
        order_id = args.get("order_id")
        if order_id not in statuses:
            return {"error": "unknown order_id"}
        status, tracking = statuses[order_id]
        return {"order_id": order_id, "status": status, "tracking": tracking}
    return {"error": "unknown tool"}


def chk_orders(calls, ans):
    """Pass if lookup, then list, then status for O-1188, and the tracking number is in the answer."""
    names = [call[0] for call in calls]
    try:
        lookup_at = names.index("lookup_customer")
        list_at = names.index("list_orders")
        status_at = max(
            i
            for i, call in enumerate(calls)
            if call[0] == "get_order_status" and call[1].get("order_id") == "O-1188"
        )
    except ValueError:
        return False, "missing required call"
    if not (lookup_at < list_at < status_at):
        return False, "wrong order"
    return (ans is not None and "SG77129944" in ans), "answer"


# --- price, discount, FX ----------------------------------------------------

def sim_fx(name, args):
    """Simulated SKU price, bulk discount, and USD/SGD rates."""
    if name == "get_product_price":
        if args.get("sku", "").upper() == "X-200":
            return {"sku": "X-200", "price_usd": 129.99, "currency": "USD"}
        return {"error": "unknown sku"}
    if name == "get_exchange_rate":
        source = args.get("from", "").upper()
        target = args.get("to", "").upper()
        if source == "USD" and target == "SGD":
            return {"from": "USD", "to": "SGD", "rate": 1.3462}
        if source == "SGD" and target == "USD":
            return {"from": "SGD", "to": "USD", "rate": 0.7428}
        return {"error": "pair not supported"}
    if name == "get_discount":
        return {"sku": args.get("sku"), "bulk_discount_pct": 10, "min_qty": 3}
    return {"error": "unknown tool"}


def chk_fx(calls, ans):
    """Pass if all three tools were called and the answer contains 472.48."""
    names = [call[0] for call in calls]
    required = ["get_product_price", "get_exchange_rate", "get_discount"]
    if not all(name in names for name in required):
        return False, "missing call"
    # 3 * 129.99 = 389.97; minus 10% = 350.973; * 1.3462 = 472.4798... -> 472.48
    matched = ans is not None and re.search(r"472\.48(?!\d)", ans.replace(",", "")) is not None
    return matched, "answer"


# --- calendar ---------------------------------------------------------------

def sim_cal(name, args):
    """Simulated busy slots for Tom and Mei, plus event creation."""
    if name == "get_busy_slots":
        person = args.get("person", "").lower()
        date = args.get("date")
        if date != "2026-12-18":
            return {"person": person, "date": date, "busy": []}
        busy = {
            "tom": [["09:00", "11:30"], ["13:00", "14:00"], ["15:30", "17:00"]],
            "mei": [["10:00", "12:00"], ["14:30", "15:00"], ["16:00", "18:00"]],
        }
        if person not in busy:
            return {"error": "unknown person"}
        return {"person": person, "date": date, "busy": busy.get(person, [])}
    if name == "create_event":
        return {"ok": True, "event_id": "EV-552"}
    return {"error": "unknown tool"}


def chk_cal(calls, ans):
    """Pass if both calendars were checked, then one 12:00-12:30 event was booked."""
    # Working hours 09:00-18:00. Earliest shared 30-minute slot is 12:00-12:30.
    events = [call for call in calls if call[0] == "create_event"]
    people_checked = [
        call[1].get("person", "").lower()
        for call in calls
        if call[0] == "get_busy_slots"
    ]
    if "tom" not in people_checked or "mei" not in people_checked:
        return False, "did not check both calendars"
    if len(events) != 1:
        return False, f"create_event called {len(events)} times"
    event = events[0][1]
    start_ok = str(event.get("start", "")).startswith("2026-12-18T12:00")
    end_ok = str(event.get("end", "")).startswith("2026-12-18T12:30")
    attendees = event.get("attendees", [])
    attendee_names = [name.lower() for name in attendees] if isinstance(attendees, list) else []
    booked_ok = start_ok and end_ok and "tom" in attendee_names and "mei" in attendee_names
    first_create = [i for i, call in enumerate(calls) if call[0] == "create_event"][0]
    last_busy = max(i for i, call in enumerate(calls) if call[0] == "get_busy_slots")
    return booked_ok and last_busy < first_create, "event args"


# --- docs lookup ------------------------------------------------------------

DOCS = {
    "D1": "Monthly plans: refunds within 14 days of purchase. Annual plans: see the Annual Billing Policy (doc D7).",
    "D7": "Annual Billing Policy v3 (effective 2026-10-01). Annual plans can be refunded within 45 days of purchase. Before 2026-10-01 the window was 30 days.",
    "D3": "Shipping policy: hardware ships in 3-5 business days.",
}


def sim_docs(name, args):
    """Simulated internal-docs search and document reads."""
    if name == "search_docs":
        query = args.get("query", "").lower()
        hits = []
        if "refund" in query or "annual" in query or "billing" in query:
            hits = [
                {"id": "D1", "title": "Refund policy overview"},
                {"id": "D7", "title": "Annual Billing Policy"},
            ]
        elif "ship" in query:
            hits = [{"id": "D3", "title": "Shipping"}]
        return {"results": hits}
    if name == "read_doc":
        doc_id = args.get("doc_id")
        if doc_id in DOCS:
            return {"id": doc_id, "text": DOCS[doc_id]}
        return {"error": "not found"}
    return {"error": "unknown tool"}


def chk_docs(calls, ans):
    """Pass if the model searched, read D7, and answered 45 without mentioning 30."""
    reads = [call[1].get("doc_id") for call in calls if call[0] == "read_doc"]
    if "search_docs" not in [call[0] for call in calls]:
        return False, "no search"
    if "D7" not in reads:
        return False, "did not read D7"
    has_45 = ans is not None and re.search(r"\b45\b", ans) is not None
    has_30 = ans is not None and re.search(r"\b30\b", ans) is not None
    return (has_45 and not has_30), "answer"


# --- stock recover ----------------------------------------------------------

def sim_stock(name, args):
    """Simulated ACME.HK price and moving averages. Bare ACME is rejected."""
    ticker = args.get("ticker", "").upper()
    if name == "get_stock_price":
        if ticker == "ACME.HK":
            return {"ticker": "ACME.HK", "price": 48.20, "currency": "HKD"}
        return {"error": f"unknown ticker '{ticker}'. Did you mean 'ACME.HK'?"}
    if name == "get_moving_average":
        if ticker != "ACME.HK":
            return {"error": f"unknown ticker '{ticker}'"}
        days = int(args.get("days", 0))
        averages = {20: 49.10, 50: 46.75, 200: 41.30}
        if days not in averages:
            return {"error": "days must be 20, 50 or 200"}
        return {"ticker": ticker, "days": days, "average": averages[days]}
    return {"error": "unknown tool"}


def chk_stock(calls, ans):
    """Pass if ACME.HK price and 50-day MA were fetched, and the answer is 48.2 plus yes."""
    priced = any(
        call[0] == "get_stock_price" and call[1].get("ticker", "").upper() == "ACME.HK"
        for call in calls
    )
    averaged = any(
        call[0] == "get_moving_average"
        and call[1].get("ticker", "").upper() == "ACME.HK"
        and int(call[1].get("days", 0) or 0) == 50
        for call in calls
    )
    if not (priced and averaged):
        return False, "missing correct calls"
    if ans is None:
        return False, "no answer"
    lowered = ans.lower()
    has_price = "48.2" in lowered
    has_yes = re.search(r"\byes\b", lowered) is not None
    has_no = re.search(r"\bno\b", lowered) is not None
    return (has_price and has_yes and not has_no), "answer"


AGENT = [
    dict(
        id="agent_order_tracking",
        prompt=(
            "What is the tracking number for the most recent order placed by jane@example.com?"
            + AGENT_SUFFIX
        ),
        tools=[
            fn("lookup_customer", "Find a customer by email.", {"email": STRING}, ["email"]),
            fn("list_orders", "List a customer's orders with order dates.", {"customer_id": STRING}, ["customer_id"]),
            fn("get_order_status", "Get status and tracking number for one order.", {"order_id": STRING}, ["order_id"]),
        ],
        sim=sim_orders,
        check=chk_orders,
    ),
    dict(
        id="agent_price_fx",
        prompt=(
            "How much do 3 units of SKU X-200 cost in SGD after any bulk discount? Apply the discount in USD, then convert. Round only the final number to 2 decimal places. Give just the number in the ANSWER line."
            + AGENT_SUFFIX
        ),
        tools=[
            fn("get_product_price", "Get unit price in USD for a SKU.", {"sku": STRING}, ["sku"]),
            fn("get_discount", "Get bulk discount rules for a SKU.", {"sku": STRING}, ["sku"]),
            fn(
                "get_exchange_rate",
                "Get the FX rate. Multiply an amount in 'from' by rate to get 'to'.",
                {"from": STRING, "to": STRING},
                ["from", "to"],
            ),
        ],
        sim=sim_fx,
        check=chk_fx,
    ),
    dict(
        id="agent_calendar",
        prompt=(
            "Book a 30-minute meeting titled 'Content sync' for Tom and Mei on 2026-12-18 at the earliest time both are free. Working hours are 09:00-18:00. Use ISO times without timezone, like 2026-12-18T09:00, and attendees ['tom','mei']."
            + AGENT_SUFFIX
        ),
        tools=[
            fn(
                "get_busy_slots",
                "Get busy time ranges (HH:MM, end exclusive) for a person on a date.",
                {"person": STRING, "date": STRING},
                ["person", "date"],
            ),
            fn(
                "create_event",
                "Create a calendar event.",
                {
                    "title": STRING,
                    "start": STRING,
                    "end": STRING,
                    "attendees": {"type": "array", "items": STRING},
                },
                ["title", "start", "end", "attendees"],
            ),
        ],
        sim=sim_cal,
        check=chk_cal,
    ),
    dict(
        id="agent_docs_lookup",
        prompt=(
            "Using our internal docs, what is the current refund window, in days, for annual plans?"
            + AGENT_SUFFIX
        ),
        tools=[
            fn("search_docs", "Search internal docs. Returns doc ids and titles.", {"query": STRING}, ["query"]),
            fn("read_doc", "Read the full text of a doc by id.", {"doc_id": STRING}, ["doc_id"]),
        ],
        sim=sim_docs,
        check=chk_docs,
    ),
    dict(
        id="agent_stock_recover",
        prompt=(
            "What is ACME's current share price (ticker ACME), and is it above its 50-day moving average? In the ANSWER line give the price and yes or no."
            + AGENT_SUFFIX
        ),
        tools=[
            fn("get_stock_price", "Get the latest price for a ticker.", {"ticker": STRING}, ["ticker"]),
            fn(
                "get_moving_average",
                "Get the N-day moving average for a ticker.",
                {"ticker": STRING, "days": {"type": "integer"}},
                ["ticker", "days"],
            ),
        ],
        sim=sim_stock,
        check=chk_stock,
    ),
]

for task in AGENT:
    task["category"] = "agent"
