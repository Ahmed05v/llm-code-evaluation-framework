import argparse
from collections import Counter
from copy import deepcopy
import csv
import inspect
import json
from pathlib import Path

from fixtures import PROBLEMS


def evaluate():
    rows = []
    for problem, (cases, candidates) in PROBLEMS.items():
        for candidate in candidates:
            label = {"problem": problem, "candidate": candidate.name}
            source = candidate.invalid_source
            if candidate.function is not None:
                source = inspect.getsource(candidate.function)
            try:
                compile(source, f"<fixture:{candidate.name}>", "exec")
            except SyntaxError as error:
                rows.append({**label, "case": None, "status": "syntax_error",
                             "expected": None, "actual": None, "detail": error.msg})
                continue
            if candidate.function is None:
                raise ValueError("A syntactically valid fixture needs a registered callable.")
            for case in cases:
                record = {**label, "case": case.name, "expected": case.expected}
                try:
                    actual = candidate.function(*deepcopy(case.arguments))
                except Exception as error:
                    rows.append({**record, "status": "runtime_error", "actual": None, "detail": type(error).__name__})
                    continue
                matches = type(actual) is type(case.expected) and actual == case.expected
                status = "pass" if matches else "wrong_answer"
                rows.append({**record, "status": status, "actual": actual, "detail": ""})
    return {"summary": dict(sorted(Counter(row["status"] for row in rows).items())), "results": rows}


def write_reports(report, directory):
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    columns = ("problem", "candidate", "case", "status", "expected", "actual", "detail")
    with (directory / "results.csv").open("w", newline="", encoding="utf-8") as handle:
        csv_writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
        csv_writer.writeheader()
        for row in report["results"]:
            csv_writer.writerow({**row, "expected": json.dumps(row["expected"]), "actual": json.dumps(row["actual"])})


def main():
    parser = argparse.ArgumentParser(description="Evaluate bundled, trusted candidate fixtures.")
    parser.add_argument("--output", type=Path, default=Path("reports"))
    args = parser.parse_args()
    report = evaluate()
    write_reports(report, args.output)
    print(json.dumps(report["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
