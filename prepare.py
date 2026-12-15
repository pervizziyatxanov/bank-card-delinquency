"""Create the small, non-demographic study extract from UCI dataset 350."""
import argparse
import csv
import hashlib
import io
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
SOURCE = "https://archive.ics.uci.edu/static/public/350/data.csv"
DIGEST = "45bcf4df62ff2e237a74eb155cabfb4bbbc171219a0637daef44fdad07503dd0"
COLUMNS = {
    "ID": "client_id", "X1": "credit_limit", "X12": "sep_bill",
    "X11": "apr", "X10": "may", "X9": "jun", "X8": "jul",
    "X7": "aug", "X6": "sep", "Y": "default_next",
}


def extract(raw):
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("The UCI file differs from the reviewed release. Verify its schema and provenance.")
    records = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    destination = io.StringIO()
    writer = csv.writer(destination, lineterminator="\n")
    writer.writerow(COLUMNS.values())
    writer.writerows([row[k] for k in COLUMNS] for row in records)
    return destination.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path, nargs="?", help="Local UCI data.csv instead of HTTPS")
    args = parser.parse_args()
    if args.csv_file:
        source = args.csv_file.read_bytes()
    else:
        with urlopen(SOURCE, timeout=45) as response:
            source = response.read()
    (ROOT / "data" / "clients.csv").write_bytes(extract(source).encode())
