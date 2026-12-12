![Task Workbench. A black cat pulls a red row from a folded spreadsheet.](docs/assets/cover.png)

<div align="center">

[Try the sample](#where-did-20020-go)　·　[Claude](plugins/task-workbench/README.md)　·　[Codex](codex-plugins/task-workbench/README.md)　·　[한국어](README.ko.md)

</div>

# Task Workbench

When a spreadsheet loses three rows, do you know exactly why its total changed? Task Workbench helps you trace the difference, then checks whether the files you plan to deliver meet the requirements.

## Where did 200.20 go?

![Seven rows become four. Only one removed row had a numeric amount. The total falls from 475.50 to 275.30.](docs/assets/demo.gif)

The [original export](practice/raw.csv) has seven rows. The [revised export](practice/candidate.csv) has four. Of the three missing rows, one carries the entire difference.

| Order | What disappeared | Effect on the sum |
| :--- | :--- | ---: |
| A02 | A second line for 200.20 | −200.20 |
| A03 | An empty amount | Excluded from both sums |
| A05 | The word *oops* | Excluded from both sums |

That explains the arithmetic. Was the second A02 a duplicate? A customer could have ordered two items at the same price. Before dropping a line, check what the ID represents.

## Choose how to work

| You have | Start here | What gets checked |
| :--- | :--- | :--- |
| A few rows you can paste into chat | [Claude plugin](plugins/task-workbench/README.md) | Totals, repeated IDs and a checklist you supply |
| A folder of exports and a delivery contract | [Codex desktop plugin](codex-plugins/task-workbench/README.md) | Local CSV, TSV and JSON files, with report labels hidden by default in the skills |
| A project with its own requirements | [Project toolkit](START.md) | Five skills covering scope, analysis, app delivery, verification and explaining decisions |

### Run the example on your machine

The command-line tools use the Python 3.10+ standard library. From the repository root, compare the two sample files.

```sh
python tools/tablecheck.py compare practice/raw.csv practice/candidate.csv --key order_id --numeric amount --group region
```

Look for `-200.20` under `numeric_delta`. The totals include the refund of 50.00 in both files. Missing and invalid amounts have separate counts.

To try a failing handoff, run this check on the sample folder.

```sh
python tools/artifactcheck.py practice/artifacts.json --workspace practice
```

Expect exit code 1. The sample includes the orders file but omits the required summary. The [walkthrough](docs/practice.md) shows how to prepare a summary and test it in a separate folder.

### Install a plugin

<details>
<summary>Claude Code</summary>

```sh
claude plugin marketplace add Love-Ash/task-workbench
claude plugin install task-workbench@workbench
```

Paste two small tables using the same aliases for each order. This edition cannot inspect local files.

</details>

<details>
<summary>Codex with local file access</summary>

```sh
codex plugin marketplace add Love-Ash/task-workbench
codex plugin add task-workbench@workbench
```

Use the [desktop tool examples](codex-plugins/task-workbench/README.md) for redacted reports and per-key changes. These options belong to the tools bundled with that plugin. The original tools at the repository root have their own [reference](docs/tools.md).

</details>

## Before sharing

Keep the original export. Replace names with stable aliases and use only the columns you need. Even a redacted report can expose amounts or identify a small group. The local tools make no network requests. Your chat provider can process the content and tool results you give it.

[Privacy](plugins/task-workbench/PRIVACY.md) · [Report an issue](https://github.com/Love-Ash/task-workbench/issues) · [MIT license](LICENSE)
