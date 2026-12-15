"""Run from any directory with Python 3.10+ and SQLite 3.25+."""
import argparse
import csv
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORTS = {
    "transitions": "band, aug_group, sep_group",
    "monthly": "band, month_no",
    "portfolio_matrix": "aug_group, sep_group",
    "prior_history": "sep_group, months_delayed",
}


def load(source):
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.executescript((ROOT / "sql/01_clients.sql").read_text())
    cols = [r["name"] for r in db.execute("PRAGMA table_info(clients)")]
    with source.open(encoding="utf-8-sig", newline="") as stream, db:
        rows = csv.reader(stream)
        if next(rows, []) != cols:
            raise ValueError("Unexpected field names or column order")
        slots = ",".join("?" for _ in cols)
        db.executemany(f"INSERT INTO clients VALUES ({slots})",
                       (tuple(map(int, row)) for row in rows))
    db.executescript((ROOT / "sql/02_views.sql").read_text())
    return db


def reports(db):
    return {view: [dict(r) for r in db.execute(f"SELECT * FROM {view} ORDER BY {order}")]
            for view, order in REPORTS.items()}


def reconcile(result, n, defaults):
    for name in ("portfolio_matrix", "transitions", "prior_history"):
        table = result[name]
        count = "n" if name == "portfolio_matrix" else "clients"
        if (sum(r[count] for r in table), sum(r["defaults"] for r in table)) != (n, defaults):
            raise ValueError(f"Reconciliation failed for {name}")
    for band in range(4):
        months = [r for r in result["monthly"] if r["band"] == band]
        base = sum(r["clients"] for r in result["transitions"] if r["band"] == band)
        if [r["month_no"] for r in months] != list(range(4, 10)) or any(
                r["clients"] != base for r in months):
            raise ValueError("Incomplete client panel")
        for a, b in zip(months, months[1:]):
            if a["two_plus"] + b["entered"] - b["exited"] != b["two_plus"]:
                raise ValueError("Monthly flows do not reconcile")


def main(save_db=False):
    db = load(ROOT / "data/clients.csv")
    result = reports(db)
    n, defaults = db.execute("SELECT COUNT(*), SUM(default_next) FROM clients").fetchone()
    if (n, defaults) != (30000, 6636):
        raise ValueError("Input differs from the reference release")
    reconcile(result, n, defaults)
    out = ROOT / "docs"
    out.mkdir(exist_ok=True)
    for name, rows in result.items():
        with (out / f"{name}.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    payload = {name: result[name] for name in ("transitions", "monthly")}
    template = (ROOT / "web/template.html").read_text(encoding="utf-8")
    html = template.replace("__DATA__", json.dumps(payload, separators=(",", ":")))
    (ROOT / "dashboard.html").write_text(html, encoding="utf-8")
    if save_db:
        local = sqlite3.connect(ROOT / "portfolio.sqlite")
        db.backup(local)
        local.close()
    db.close()
    print(f"{n:,} clients | {defaults:,} next-month defaults | {defaults / n:.2%}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", action="store_true", help="Refresh the optional portfolio.sqlite file")
    main(parser.parse_args().db)
