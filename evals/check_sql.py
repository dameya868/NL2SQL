"""Run the generated SQL and the reference SQL, then compare the rows."""
import sqlite3

# Small fixed dataset. CHANGE THIS to match your agent's schema.
SCHEMA = """
CREATE TABLE orders (id INTEGER, region TEXT, amount REAL);
INSERT INTO orders VALUES (1,'North',100),(2,'South',250),(3,'North',50),(4,'East',300);
"""


def run(sql):
    db = sqlite3.connect(":memory:")
    db.executescript(SCHEMA)
    db.execute("PRAGMA query_only = ON")  # generated SQL cannot write
    return sorted(db.execute(sql).fetchall(), key=repr)


def get_assert(output, context):
    sql = output.strip().removeprefix("```sql").removesuffix("```").strip()
    expected = run(context["vars"]["expected_sql"])
    try:
        actual = run(sql)
    except Exception as exc:
        return {"pass": False, "score": 0, "reason": f"SQL error: {exc}"}
    ok = actual == expected
    return {"pass": ok, "score": int(ok), "reason": f"expected {expected}, got {actual}"}
