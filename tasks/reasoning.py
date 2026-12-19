"""Reasoning / data tasks. Each one has a single exact answer."""
import datetime
import itertools
import random

REASONING_SUFFIX = "\n\nThink it through, then end with one line: ANSWER: <answer>"

# Seeded sales rows. The CSV in the prompt is generated from this table.
_rng = random.Random(1216)
_regions = ["APAC", "EMEA", "AMER"]
_sales_rows = []
for _ in range(30):
    month = _rng.randint(1, 12)
    day = _rng.randint(1, 28)
    _sales_rows.append((
        f"2026-{month:02d}-{day:02d}",
        _rng.choice(_regions),
        _rng.randint(1, 9),
        round(_rng.uniform(5, 200), 2),
    ))

SALES_CSV = "date,region,units,unit_price\n" + "\n".join(
    f"{date},{region},{units},{price}"
    for date, region, units, price in _sales_rows
)
Q3_APAC_REVENUE = round(
    sum(
        units * price
        for date, region, units, price in _sales_rows
        if region == "APAC" and 7 <= int(date[5:7]) <= 9
    ),
    2,
)


def _digit_sum_count(limit, target):
    return sum(
        1
        for value in range(1, limit + 1)
        if sum(map(int, str(value))) == target
    )


DIGIT_SUM_COUNT = _digit_sum_count(10000, 20)

_target_day = datetime.date(2026, 12, 16) + datetime.timedelta(days=1000)
DATE_MATH_ANSWER = _target_day.strftime("%A") + " " + _target_day.isoformat()

# Seating puzzle. Brute force confirms a unique solution.
_PEOPLE = ["Ava", "Ben", "Chen", "Dev", "Eli"]


def _seating_ok(order):
    pos = {person: index + 1 for index, person in enumerate(order)}
    return (
        abs(pos["Ava"] - pos["Ben"]) == 1
        and pos["Chen"] in (1, 5)
        and pos["Dev"] > pos["Eli"]
        and pos["Ava"] != 3
        and abs(pos["Chen"] - pos["Eli"]) > 1
        and pos["Ben"] % 2 == 0
        and pos["Dev"] != 5
    )


_solutions = [order for order in itertools.permutations(_PEOPLE) if _seating_ok(order)]
assert len(_solutions) == 1, _solutions
SEATING_ANSWER = " ".join(_solutions[0])

REASONING = [
    dict(
        id="reason_csv_revenue",
        prompt=(
            "Here is a CSV of sales:\n\n"
            + SALES_CSV
            + "\n\nWhat is the total revenue (units * unit_price) for region APAC in Q3 2026 (July 1 to September 30)? Give the number rounded to 2 decimals, no currency sign."
            + REASONING_SUFFIX
        ),
        expected=f"{Q3_APAC_REVENUE:.2f}",
        kind="number",
    ),
    dict(
        id="reason_digit_sum",
        prompt=(
            "How many integers from 1 to 10000 inclusive have a digit sum of exactly 20? Give just the integer."
            + REASONING_SUFFIX
        ),
        expected=str(DIGIT_SUM_COUNT),
        kind="number",
    ),
    dict(
        id="reason_date_math",
        prompt=(
            "What date is exactly 1000 days after 2026-12-16, and what weekday is it? Answer in the form 'Weekday YYYY-MM-DD'."
            + REASONING_SUFFIX
        ),
        expected=DATE_MATH_ANSWER,
        kind="text",
    ),
    dict(
        id="reason_seating",
        prompt=(
            "Five people, Ava, Ben, Chen, Dev and Eli, sit in seats 1 to 5 in a row. Rules: Ava sits next to Ben. Chen sits at one end. Dev sits in a higher-numbered seat than Eli. Ava is not in seat 3. Chen and Eli are not next to each other. Ben is in an even-numbered seat. Dev is not in seat 5. List who sits in seats 1 to 5, in order, separated by single spaces."
            + REASONING_SUFFIX
        ),
        expected=SEATING_ANSWER,
        kind="text",
    ),
]

for task in REASONING:
    task["category"] = "reasoning"
