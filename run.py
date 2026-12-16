"""Run the two project queries with the sample data. Use --live for OriginChainDB."""
import argparse
import json
from pathlib import Path
import sqlite3

HOME = Path(__file__).resolve().parent
TABLE = 'unishop.reviews'
FIELDS = ['id', 'stars', 'votes']
CREATE = 'CREATE TABLE unishop.reviews (id TEXT PRIMARY KEY, stars BIGINT, votes BIGINT);'
QUESTIONS = ['SELECT AVG(stars) AS simple_mean\nFROM unishop.reviews;',
 'SELECT SUM(stars * votes) AS points, SUM(votes) AS readers\nFROM unishop.reviews;']


def read_sample():
    records = json.loads((HOME / "sample.json").read_text(encoding="utf8"))
    if not records or any(set(r) != set(FIELDS) for r in records):
        raise ValueError(f"Expected one or more records with fields {FIELDS}")
    if len({r["id"] for r in records}) != len(records):
        raise ValueError("Give each sample a distinct id")
    return records


def preview(records):
    # SQLite is for quick, offline experiments. The connected run uses the SDK.
    db = sqlite3.connect(":memory:")
    try:
        db.execute("ATTACH ':memory:' AS unishop")
        db.execute("PRAGMA case_sensitive_like=ON")
        db.execute(CREATE)
        slots = ", ".join(["?"] * len(FIELDS))
        db.executemany(f"INSERT INTO {TABLE} VALUES ({slots})",
                       [[row[key] for key in FIELDS] for row in records])
        results = []
        for query in QUESTIONS:
            if " ILIKE " in query:
                db.execute("PRAGMA case_sensitive_like=OFF")
                query = query.replace(" ILIKE ", " LIKE ")
            cur = db.execute(query)
            # Preserve duplicate column names when comparing two related records.
            names = [c[0] for c in cur.description]
            if len(names) != len(set(names)):
                names = query.splitlines()[0][7:].split(", ")
            results.append([dict(zip(names, row)) for row in cur])
        return results
    finally:
        db.close()


def connected(db, records, load):
    if load:
        if TABLE in db.schemas.list():
            raise SystemExit(f"{TABLE} already exists. Use --live without --load or choose a fresh sandbox.")
        db.sql.run(CREATE)
        slots = ", ".join(f"${j+1}" for j in range(len(FIELDS)))
        for record in records:
            db.sql.run(f"INSERT INTO {TABLE} VALUES ({slots})", [record[key] for key in FIELDS])
    return [db.sql.run(q).rows for q in QUESTIONS]


def compare(results):
    expected = json.loads((HOME / "expected.json").read_text())
    def normalized(rows):
        def clean(row):
            short = [col.split(".")[-1] for col in row]
            keys = list(row) if len(short) != len(set(short)) else short
            return sorted(zip(keys, row.values()))
        return sorted(map(clean, rows), key=repr)
    for n, (got, want) in enumerate(zip(results, expected, strict=True), 1):
        if normalized(got) != normalized(want):
            raise AssertionError(f"Step {n} differs from the original sample. Inspect the printed rows.")
    print("Verified both steps against the bundled OriginChainDB results.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--live", action="store_true", help="Use OC_URL and OC_TOKEN")
    cli.add_argument("--load", action="store_true", help="Create a new sample table in your development database")
    cli.add_argument("--check", action="store_true", help="Compare with the original sample")
    args = cli.parse_args()
    if args.load and not args.live:
        cli.error("--load requires --live")
    records = read_sample()
    if args.live:
        from originchain import Client
        with Client.from_env() as db:
            results = connected(db, records, args.load)
        print("OriginChainDB")
    else:
        results = preview(records)
        print("Offline SQLite preview")
    for step, (q, answer) in enumerate(zip(QUESTIONS, results), 1):
        print(f"\nStep {step}\n{q}\n{json.dumps(answer, indent=2)}")
    if args.check:
        compare(results)


if __name__ == "__main__":
    main()
