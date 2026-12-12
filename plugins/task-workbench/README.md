![Task Workbench. A black cat pulls a red row from a folded spreadsheet.](assets/ledger.png)

# Task Workbench

Paste two small tables into one message to find out why a total changed. Or paste a delivery checklist and an inventory to see what you can sign off on.

## Where did the 200.20 go?

> My first export has seven amounts in order. A01 is 100.10, A02 is 200.20, A03 is blank, A04 is a refund of 50.00, A02 appears again for 200.20, A05 says “oops” and A06 is 25.00. The second export keeps A01, one A02, A04 and A06 at the same amounts. Can you reconcile them?

| | First export | Second export |
| :--- | ---: | ---: |
| Rows | 7 | 4 |
| Rows with a number | 5 | 4 |
| Sum of numeric amounts | 475.50 | 275.30 |

Only one of the three dropped rows had a number. That explains the full 200.20 difference. The refund counts in both totals.

Was it safe to remove the second A02? An order can have two lines at the same price. Check the line IDs before you discard either one.

## Two more checks to try

### A refund disappears

> Each ID has one signed amount. The first list has A at 50 and a refund R at −7. The second has A at 40 and B at 20. Both lists are complete. Why did the total rise?

The total rose from 43 to 60. B added 20. Removing the refund added 7. A fell by 10. The three changes add up to 17.

### An incomplete handoff

> We need an orders table with at least four rows and a summary with an object called checks. My partial inventory lists the orders table with three data rows in total. Can I send it?

| Requirement | Verdict | Evidence |
| :--- | :--- | :--- |
| Orders table | Met | Listed in the inventory |
| At least four rows | Failed | Only three rows in the full count |
| Summary and field type | Unverified | The inventory is partial |

Fix the shortfall first. To finish the check, confirm the summary exists and share just the type of the checks field.

---

### What to share

Use the same alias for each ID in both tables. Omit names, confidential values and unrelated columns. The two skills work only with what you paste into chat. They do not open files, run programs or send data to another service.

[Privacy](PRIVACY.md) · [MIT license](LICENSE) · [Support](https://github.com/Love-Ash/task-workbench/issues)
