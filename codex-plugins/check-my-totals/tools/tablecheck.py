import csv
import json
import sys
from collections import Counter, defaultdict
from decimal import Decimal

from common import (Table, column_indexes, emit, error_message, exact_sum, key_counts, number,
                    read_table, report_parser, table_summary, utf8_console)


def inspect_table(table, numeric=(), keys=()):
    return {"command": "inspect", **table_summary(table, numeric, keys)}


def check_table(table, required=(), keys=(), numeric=(), nonnegative=(), expect_rows=None):
    if not (required or keys or numeric or nonnegative or expect_rows is not None):
        raise ValueError("Configure at least one check")
    if expect_rows is not None and expect_rows < 0:
        raise ValueError("Expected row count cannot be negative")
    columns = list(dict.fromkeys([*numeric, *nonnegative]))
    report = table_summary(table, columns, keys)
    checks = []
    if not table.rows and expect_rows != 0:
        checks.append({"name": "data_rows_present", "passed": False})
    for name, index in zip(required, column_indexes(table, required)):
        missing = sum(not row[index].strip() for row in table.rows)
        checks.append({"name": "required", "column": name, "missing_rows": missing, "passed": missing == 0})
    if keys:
        info = report["keys"]
        checks.append({"name": "complete_unique_key", **info,
                       "passed": info["missing_rows"] == 0 and info["duplicate_excess"] == 0})
    for name in columns:
        info = report["numeric"][name]
        checks.append({"name": "numeric_nonblank_values", "column": name,
                       "invalid_rows": info["invalid_count"], "passed": info["invalid_count"] == 0})
        if name in nonnegative:
            checks.append({"name": "nonnegative", "column": name,
                           "negative_rows": info["negative_count"], "passed": info["negative_count"] == 0})
    if expect_rows is not None:
        checks.append({"name": "row_count", "expected": expect_rows, "actual": len(table.rows),
                       "passed": len(table.rows) == expect_rows})
    return {"command": "check", **report, "checks": checks, "passed": all(item["passed"] for item in checks)}


def numeric_delta(before, after):
    result = {}
    for name in before:
        left = before[name]["valid_value_sum"]
        right = after[name]["valid_value_sum"]
        result[name] = str(exact_sum([Decimal(right), Decimal(left).copy_negate()])) if left is not None and right is not None else None
    return result


def keyed_changes(before, after, keys, numeric):
    """Attribute deltas only when a key selects one row in each input."""
    for table in (before, after):
        counts, missing = key_counts(table, keys)
        if missing or any(n != 1 for n in counts.values()):
            return {"available": False, "reason": "missing_or_repeated_key"}
    indexes = column_indexes(before, keys)
    def index(rows):
        return {tuple(row[i] for i in indexes): row for row in rows}

    left, right = index(before.rows), index(after.rows)
    added = right.keys() - left.keys()
    removed = left.keys() - right.keys()
    common = left.keys() & right.keys()
    result = {"available": True, "added": len(added), "removed": len(removed),
              "matched": len(common),
              "edited": sum(left[k] != right[k] for k in common), "numeric": {}}
    for name, i in zip(numeric, column_indexes(before, numeric)):
        old = {k: number(row[i]) for k, row in left.items()}
        new = {k: number(row[i]) for k, row in right.items()}
        if None in old.values() or None in new.values():
            result["numeric"][name] = {"available": False, "reason": "invalid_or_missing_amount"}
            continue
        matched = [new[k] for k in common] + [old[k].copy_negate() for k in common]
        result["numeric"][name] = {
            "available": True,
            "changed_values": sum(old[k] != new[k] for k in common),
            "added_delta": str(exact_sum([new[k] for k in added])),
            "removed_delta": str(exact_sum([old[k].copy_negate() for k in removed])),
            "matched_delta": str(exact_sum(matched)),
        }
    return result


def redact_table(report):
    """Keep totals and counts, using anonymous column and group labels."""
    source = report.get("before", report)
    names = {name: f"column_{n}" for n, name in enumerate(source["columns"], 1)}

    def rename(data):
        return {names[k]: v for k, v in data.items()}

    def summary(data):
        data.pop("input")
        data["columns"] = list(names.values())
        data["missing"] = rename(data["missing"])
        data["numeric"] = rename(data["numeric"])
        if "keys" in data:
            data["keys"]["columns"] = [names[c] for c in data["keys"]["columns"]]

    if "before" in report:
        summary(report["before"])
        summary(report["after"])
        report["numeric_delta"] = rename(report["numeric_delta"])
        changes = report.get("keyed_changes", {})
        if changes.get("available"):
            changes["numeric"] = rename(changes["numeric"])
        for n, group in enumerate(report.get("groups", []), 1):
            group["group"] = n
            for k in ("numeric_before", "numeric_after", "numeric_delta"):
                group[k] = rename(group[k])
    else:
        summary(report)
        for check in report.get("checks", []):
            if "column" in check:
                check["column"] = names[check["column"]]
            if "columns" in check:
                check["columns"] = [names[c] for c in check["columns"]]
    report["redacted"] = True


def compare_tables(before, after, numeric=(), keys=(), groups=()):
    if before.columns != after.columns:
        raise ValueError("Before and after must have identical headers in the same order")
    left = table_summary(before, numeric, keys)
    right = table_summary(after, numeric, keys)
    left_rows, right_rows = Counter(before.rows), Counter(after.rows)
    result = {"command": "compare", "before": left, "after": right,
              "row_count_delta": len(after.rows) - len(before.rows),
              "row_multiset": {"removed": sum((left_rows - right_rows).values()),
                               "added": sum((right_rows - left_rows).values()),
                               "unchanged": sum((left_rows & right_rows).values())},
              "numeric_delta": numeric_delta(left["numeric"], right["numeric"])}
    if keys:
        result["keyed_changes"] = keyed_changes(before, after, keys, numeric)
        left_keys, _ = key_counts(before, keys)
        right_keys, _ = key_counts(after, keys)
        result["key_multiset"] = {"removed": sum((left_keys - right_keys).values()),
                                  "added": sum((right_keys - left_keys).values())}
    if groups:
        indexes = column_indexes(before, groups)
        buckets = []
        for table in (before, after):
            grouped_rows = defaultdict(list)
            for row in table.rows:
                grouped_rows[tuple(row[i] for i in indexes)].append(row)
            buckets.append(grouped_rows)
        grouped = []
        group_keys = sorted(buckets[0].keys() | buckets[1].keys())
        for key in group_keys:
            summaries = []
            for table, groups_by_key in zip((before, after), buckets):
                rows = groups_by_key.get(key, [])
                subset = Table(table.name, table.sha256, table.columns, rows)
                summaries.append(table_summary(subset, numeric))
            a, b = summaries
            grouped.append({"group": dict(zip(groups, key)), "rows_before": a["row_count"],
                            "rows_after": b["row_count"], "numeric_before": a["numeric"],
                            "numeric_after": b["numeric"], "numeric_delta": numeric_delta(a["numeric"], b["numeric"])})
        result["groups"] = grouped
    return result


def main(argv=None):
    utf8_console()
    parser = report_parser(argv, description="Inspect CSV/TSV data and check explicit constraints without changing inputs.")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("inspect", "check", "compare"):
        part = commands.add_parser(name)
        part.add_argument("file")
        if name == "compare":
            part.add_argument("after")
            part.add_argument("--group", action="append", default=[])
        part.add_argument("--numeric", action="append", default=[])
        part.add_argument("--key", action="append", default=[])
        part.add_argument("--delimiter")
        part.add_argument("--encoding", default="utf-8-sig")
        part.add_argument("--output")
        part.add_argument("--redact", action="store_true", help="Omit identifying labels and input hashes")
        if name == "check":
            part.add_argument("--required", action="append", default=[])
            part.add_argument("--nonnegative", action="append", default=[])
            part.add_argument("--expect-rows", type=int)
    args = parser.parse_args(argv)
    try:
        table = read_table(args.file, args.delimiter, args.encoding)
        if args.command == "inspect":
            report = inspect_table(table, args.numeric, args.key)
        elif args.command == "check":
            report = check_table(table, args.required, args.key, args.numeric, args.nonnegative, args.expect_rows)
        else:
            after = read_table(args.after, args.delimiter, args.encoding)
            report = compare_tables(table, after, args.numeric, args.key, args.group)
        if args.redact:
            redact_table(report)
        emit(report, args.output)
        return 1 if report.get("passed") is False else 0
    except (OSError, ValueError, csv.Error, UnicodeError, LookupError) as error:
        sys.stderr.write(json.dumps({"error": error_message(error, args.redact)}, ensure_ascii=False) + "\n")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
