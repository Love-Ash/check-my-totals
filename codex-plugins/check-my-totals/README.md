![Check My Totals. A black cat pulls a red row from a folded spreadsheet.](assets/ledger.png)

# Check My Totals

Compare local CSV or TSV exports and check your delivery folder against a list of requirements. Both tools use the Python standard library.

## Where did the 200.20 go?

Compare the [original](practice/raw.csv) and [revised](practice/candidate.csv) exports included in this package. They contain synthetic orders.

| | First export | Second export |
| :--- | ---: | ---: |
| Rows | 7 | 4 |
| Rows with a number | 5 | 4 |
| Sum of numeric amounts | 475.50 | 275.30 |

Only one of the three dropped rows had a number. That explains the full 200.20 difference. The refund counts in both totals.

Was it safe to remove the second A02? An order can have two lines at the same price. Check the line IDs before you discard either one.

## Run the example

Use Python 3.10 or later. Run the following from the package folder. If your interpreter is called `python3`, use that name instead.

```sh
python -B tools/tablecheck.py check practice/raw.csv --key order_id --required amount --numeric amount --redact
python -B tools/tablecheck.py check practice/candidate.csv --key order_id --required amount --numeric amount --redact
python -B tools/tablecheck.py compare practice/raw.csv practice/candidate.csv --key order_id --numeric amount --group region --redact
```

The first check fails and the second passes. The comparison still reports `keyed_changes.available` as false. The repeated ID prevents a unique match.

With complete, unique keys, `keyed_changes` separates new amounts, the effect of removing old amounts and changes to retained records. A removed refund increases the total. Missing or invalid values prevent attribution for that amount column. Identifiers keep leading zeros.

## Check a delivery

```sh
python -B tools/artifactcheck.py practice/artifacts.json --workspace practice --redact
```

Expect exit 1. The CSV meets its conditions but the second item, a summary, is missing. Adapt the [example contract](practice/artifacts.json) to your own requirements. JSON checks cover top-level fields only.

Exit 0 means a report ran or the explicit checks passed. Exit 1 means a condition failed. Exit 2 means an input or option problem. The examples use synthetic data.

## Data handling

The tools read files into memory. Redaction replaces column names with numbered columns in header order and labels groups by number. Artifact numbers follow contract order. Values and statistics can still be sensitive. See the [privacy notice](PRIVACY.md).

The tools and examples build on [Check My Totals](https://github.com/Love-Ash/check-my-totals) under the [MIT license](LICENSE).

## Ask in Codex

> Compare the two exports and report the change in valid amounts. Which rows need my attention before I accept the revised file?

> For orders with unique IDs, split the total change into new orders, removed refunds and corrections to existing amounts.

> Check my delivery folder against this contract. Which files are missing, and which fields have the wrong type?
