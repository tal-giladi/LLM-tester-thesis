"""DEVELOPMENT domain (not held out). Contains the acceptance example and the
hand-written plans, including one deliberately faulty tester expectation."""
import random
from datetime import date, timedelta

DDL = """
CREATE TABLE customers (
  customer_id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  signup_date TEXT NOT NULL            -- ISO date YYYY-MM-DD
);
CREATE TABLE orders (
  order_id INTEGER PRIMARY KEY,
  customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
  order_date TEXT NOT NULL,            -- ISO date YYYY-MM-DD
  status TEXT NOT NULL CHECK (status IN ('completed','cancelled','refunded')),
  amount INTEGER NOT NULL              -- whole currency units
);
"""

DEFS = ("The reporting date is pinned to 2024-03-15; never use the current date. "
        "'Last month' is the previous calendar month, 2024-02-01 through 2024-02-29 inclusive. "
        "A purchase is an order with status 'completed'; cancelled and refunded orders do not count.")

_FEB = "status='completed' AND order_date >= '2024-02-01' AND order_date < '2024-03-01'"


def build(seed):
    r = random.Random(1000 + seed)
    rows, n = [], r.randint(8, 12)
    for i in range(1, n + 1):
        rows.append(("INSERT INTO customers VALUES (?,?,?)",
                     (i, f"Customer {i}", f"2023-{r.randint(1, 12):02d}-{r.randint(1, 28):02d}")))
    edge = ["2024-01-31", "2024-02-01", "2024-02-29", "2024-03-01"]
    oid = 0
    for _ in range(r.randint(25, 40)):
        c = r.randint(1, n)
        d = r.choice(edge) if r.random() < 0.3 else (date(2024, 1, 5) + timedelta(days=r.randint(0, 69))).isoformat()
        st = r.choices(["completed", "cancelled", "refunded"], [0.7, 0.2, 0.1])[0]
        if seed == 0 and c == 1 and d.startswith("2024-02"):
            c = 2  # acceptance fixture: in the base state customer 1 has no February purchase
        oid += 1
        rows.append(("INSERT INTO orders VALUES (?,?,?,?,?)", (oid, c, d, st, r.randint(5, 200))))
    if seed == 1:  # ...and in state 1 customer 1 certainly has one
        rows.append(("INSERT INTO orders VALUES (?,?,?,?,?)", (oid + 1, 1, "2024-02-10", "completed", 40)))
    return rows


_NEW_ORDER = {"name": "new_order", "sql": "SELECT COALESCE(MAX(order_id),0)+1 FROM orders"}

HANDWRITTEN = {
    "shop_q1": [
        {"requirement": "A customer whose first qualifying purchase falls in last month is counted.",
         "preconditions": {"bindings": [
             {"name": "new_customer", "sql": "SELECT COALESCE(MAX(customer_id),0)+1 FROM customers"}, _NEW_ORDER],
             "checks": []},
         "edit": {"description": "add a brand-new customer with one completed order on 2024-02-14",
                  "statements": ["INSERT INTO customers VALUES (:new_customer, 'Test Customer', '2024-01-05')",
                                 "INSERT INTO orders VALUES (:new_order, :new_customer, '2024-02-14', 'completed', 25)"]},
         "expected": {"relation": "scalar_delta", "value": 1},
         "rationale": "The new customer had no purchase before and now has one qualifying purchase in February 2024."},
        {"requirement": "A customer is counted once however many qualifying purchases they made last month.",
         "preconditions": {"bindings": [
             {"name": "buyer", "sql": f"SELECT customer_id FROM orders WHERE {_FEB} ORDER BY customer_id LIMIT 1"},
             _NEW_ORDER], "checks": []},
         "edit": {"description": "give an already counted customer another completed order on 2024-02-20",
                  "statements": ["INSERT INTO orders VALUES (:new_order, :buyer, '2024-02-20', 'completed', 30)"]},
         "expected": {"relation": "unchanged"},
         "rationale": "The customer already purchased in February 2024, so the distinct count cannot change."},
        {"faulty": True,
         "requirement": "A customer who purchases last month is counted.",
         "preconditions": {"bindings": [
             {"name": "someone", "sql": "SELECT customer_id FROM customers ORDER BY customer_id LIMIT 1"}, _NEW_ORDER],
             "checks": [{"description": "the customer exists",
                         "sql": "SELECT COUNT(*) FROM customers WHERE customer_id = :someone", "op": "==", "value": 1}]},
         "edit": {"description": "give an existing customer a completed order on 2024-02-14",
                  "statements": ["INSERT INTO orders VALUES (:new_order, :someone, '2024-02-14', 'completed', 25)"]},
         "expected": {"relation": "scalar_delta", "value": 1},
         "rationale": "DELIBERATELY FAULTY: treats 'customer exists' as if it meant 'customer has not yet "
                      "purchased in that month'. Wrong whenever the customer was already counted."},
    ],
}

TASKS = [
    {"task_id": "shop_q1", "answer_kind": "count",
     "question": "How many distinct customers purchased last month?",
     "definitions": DEFS,
     "reference_sql": f"SELECT COUNT(DISTINCT customer_id) FROM orders WHERE {_FEB}",
     "correct_variants": [
         "SELECT COUNT(*) FROM (SELECT customer_id FROM orders WHERE status='completed' "
         "AND order_date BETWEEN '2024-02-01' AND '2024-02-29' GROUP BY customer_id)"],
     "mutants": [
         {"id": "always_zero", "doc": "Ignores the data and returns 0.", "sql": "SELECT 0"},
         {"id": "no_distinct", "doc": "Counts orders instead of distinct customers.",
          "sql": f"SELECT COUNT(customer_id) FROM orders WHERE {_FEB}"},
         {"id": "no_status", "doc": "Counts cancelled and refunded orders as purchases.",
          "sql": "SELECT COUNT(DISTINCT customer_id) FROM orders WHERE order_date >= '2024-02-01' AND order_date < '2024-03-01'"},
         {"id": "boundary", "doc": "Includes 2024-03-01 in last month.",
          "sql": "SELECT COUNT(DISTINCT customer_id) FROM orders WHERE status='completed' AND order_date >= '2024-02-01' AND order_date <= '2024-03-01'"},
     ]},
    {"task_id": "shop_q2", "answer_kind": "sum",
     "question": "What was the total amount of purchases last month?",
     "definitions": DEFS + " If there were no purchases the answer is 0.",
     "reference_sql": f"SELECT COALESCE(SUM(amount),0) FROM orders WHERE {_FEB}",
     "correct_variants": [
         "SELECT COALESCE((SELECT SUM(amount) FROM orders WHERE status='completed' AND order_date BETWEEN '2024-02-01' AND '2024-02-29'),0)"],
     "mutants": [
         {"id": "no_status", "doc": "Sums cancelled and refunded orders too.",
          "sql": "SELECT COALESCE(SUM(amount),0) FROM orders WHERE order_date >= '2024-02-01' AND order_date < '2024-03-01'"},
         {"id": "wrong_month", "doc": "Sums the reporting month (March) instead of the previous month.",
          "sql": "SELECT COALESCE(SUM(amount),0) FROM orders WHERE status='completed' AND order_date >= '2024-03-01' AND order_date < '2024-04-01'"},
         {"id": "count_not_sum", "doc": "Counts purchases instead of summing amounts.",
          "sql": f"SELECT COUNT(*) FROM orders WHERE {_FEB}"},
     ]},
]
