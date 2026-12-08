"""HELD-OUT domain. No example, prompt or hand-written plan uses this schema."""
import random
from datetime import date, timedelta

DDL = """
CREATE TABLE members (
  member_id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  joined_on TEXT NOT NULL,             -- ISO date YYYY-MM-DD
  tier TEXT NOT NULL CHECK (tier IN ('standard','premium'))
);
CREATE TABLE books (
  book_id INTEGER PRIMARY KEY,
  title TEXT NOT NULL,
  genre TEXT NOT NULL CHECK (genre IN ('science','fiction','history','children'))
);
CREATE TABLE loans (
  loan_id INTEGER PRIMARY KEY,
  member_id INTEGER NOT NULL REFERENCES members(member_id),
  book_id INTEGER NOT NULL REFERENCES books(book_id),
  loaned_on TEXT NOT NULL,             -- ISO date YYYY-MM-DD
  due_on TEXT NOT NULL,                -- ISO date YYYY-MM-DD
  returned_on TEXT                     -- ISO date, NULL while the book is still out
);
"""

_PIN = "The reporting date is pinned to 2024-06-10; never use the current date. "


def build(seed):
    r = random.Random(2000 + seed)
    rows = []
    n_m, n_b = r.randint(10, 15), r.randint(8, 12)
    for i in range(1, n_m + 1):
        rows.append(("INSERT INTO members VALUES (?,?,?,?)",
                     (i, f"Member {i}", f"20{r.randint(19, 23)}-{r.randint(1, 12):02d}-{r.randint(1, 28):02d}",
                      r.choice(["standard", "premium"]))))
    genres = ["science", "fiction", "history", "children"]
    for i in range(1, n_b + 1):
        rows.append(("INSERT INTO books VALUES (?,?,?)", (i, f"Book {i}", genres[i % 4] if i <= 4 else r.choice(genres))))
    borrowers = r.sample(range(1, n_m + 1), n_m - r.randint(2, 4))  # some members never borrow
    loan_edges = ["2023-12-31", "2024-01-01", "2024-06-10"]
    due_edges = ["2024-06-09", "2024-06-10", "2024-06-11"]
    for lid in range(1, r.randint(30, 45) + 1):
        loaned = date.fromisoformat(r.choice(loan_edges)) if r.random() < 0.2 \
            else date(2023, 9, 1) + timedelta(days=r.randint(0, 283))
        due = date.fromisoformat(r.choice(due_edges)) if r.random() < 0.3 else loaned + timedelta(days=21)
        returned = None if r.random() < 0.45 else (loaned + timedelta(days=r.randint(1, 30))).isoformat()
        rows.append(("INSERT INTO loans VALUES (?,?,?,?,?,?)",
                     (lid, r.choice(borrowers), r.randint(1, n_b), loaned.isoformat(), due.isoformat(), returned)))
    return rows


TASKS = [
    {"task_id": "library_q1", "answer_kind": "count",
     "question": "How many loans are currently overdue?",
     "definitions": _PIN + "A loan is overdue when the book has not been returned (returned_on is NULL) and its "
                    "due date is strictly before the reporting date. A loan due on the reporting date is not overdue.",
     "reference_sql": "SELECT COUNT(*) FROM loans WHERE returned_on IS NULL AND due_on < '2024-06-10'",
     "correct_variants": ["SELECT COUNT(loan_id) FROM loans WHERE returned_on IS NULL AND date(due_on) <= date('2024-06-09')"],
     "mutants": [
         {"id": "boundary", "doc": "Treats loans due on the reporting date as overdue.",
          "sql": "SELECT COUNT(*) FROM loans WHERE returned_on IS NULL AND due_on <= '2024-06-10'"},
         {"id": "ignores_return", "doc": "Counts returned loans whose due date has passed.",
          "sql": "SELECT COUNT(*) FROM loans WHERE due_on < '2024-06-10'"},
         {"id": "wrong_column", "doc": "Compares the loan date instead of the due date.",
          "sql": "SELECT COUNT(*) FROM loans WHERE returned_on IS NULL AND loaned_on < '2024-06-10'"},
     ]},
    {"task_id": "library_q2", "answer_kind": "count",
     "question": "How many distinct members borrowed at least one science book this year?",
     "definitions": _PIN + "'This year' is 2024-01-01 through the reporting date, inclusive at both ends. A loan "
                    "belongs to the day in loaned_on; whether the book was returned does not matter. "
                    "A science book is a book whose genre is 'science'.",
     "reference_sql": "SELECT COUNT(DISTINCT l.member_id) FROM loans l JOIN books b ON b.book_id = l.book_id "
                      "WHERE b.genre = 'science' AND l.loaned_on >= '2024-01-01' AND l.loaned_on <= '2024-06-10'",
     "correct_variants": ["SELECT COUNT(*) FROM (SELECT DISTINCT member_id FROM loans WHERE loaned_on BETWEEN "
                          "'2024-01-01' AND '2024-06-10' AND book_id IN (SELECT book_id FROM books WHERE genre = 'science'))"],
     "mutants": [
         {"id": "no_distinct", "doc": "Counts loans instead of distinct members.",
          "sql": "SELECT COUNT(l.member_id) FROM loans l JOIN books b ON b.book_id = l.book_id "
                 "WHERE b.genre = 'science' AND l.loaned_on >= '2024-01-01' AND l.loaned_on <= '2024-06-10'"},
         {"id": "no_genre", "doc": "Counts borrowers of any genre.",
          "sql": "SELECT COUNT(DISTINCT member_id) FROM loans WHERE loaned_on >= '2024-01-01' AND loaned_on <= '2024-06-10'"},
         {"id": "boundary", "doc": "Excludes loans made on 2024-01-01.",
          "sql": "SELECT COUNT(DISTINCT l.member_id) FROM loans l JOIN books b ON b.book_id = l.book_id "
                 "WHERE b.genre = 'science' AND l.loaned_on > '2024-01-01' AND l.loaned_on <= '2024-06-10'"},
     ]},
    {"task_id": "library_q3", "answer_kind": "count",
     "question": "How many members have never borrowed a book?",
     "definitions": _PIN + "'Never borrowed' means the member has no loan record at all, whatever its dates or "
                    "return status.",
     "reference_sql": "SELECT COUNT(*) FROM members m WHERE NOT EXISTS (SELECT 1 FROM loans l WHERE l.member_id = m.member_id)",
     "correct_variants": ["SELECT COUNT(*) FROM members m LEFT JOIN loans l ON l.member_id = m.member_id WHERE l.loan_id IS NULL"],
     "mutants": [
         {"id": "open_loans_only", "doc": "Counts members with no currently open loan.",
          "sql": "SELECT COUNT(*) FROM members m WHERE NOT EXISTS (SELECT 1 FROM loans l WHERE l.member_id = m.member_id AND l.returned_on IS NULL)"},
         {"id": "this_year_only", "doc": "Counts members with no loan in 2024.",
          "sql": "SELECT COUNT(*) FROM members WHERE member_id NOT IN (SELECT member_id FROM loans WHERE loaned_on >= '2024-01-01')"},
         {"id": "subtracts_loans", "doc": "Subtracts the number of loans, not the number of distinct borrowers.",
          "sql": "SELECT (SELECT COUNT(*) FROM members) - (SELECT COUNT(*) FROM loans)"},
     ]},
]
