# Check My Totals privacy notice

This notice covers the Claude and OpenAI editions of Check My Totals 0.3.0, maintained by Minjae Kwon.

## Claude edition

The two skills review what you include in the conversation. Claude receives your message, which can include identifiers, amounts and business information. Use a small excerpt and replace identifying values with consistent aliases before sharing it. The skills have no file access or external service connection of their own.

## OpenAI desktop edition

The local Python tools read the tables, contract and delivery files you select. They process the files in memory without sending network requests. The host can see your instructions, file paths, command arguments, results and diagnostics. The skills request redacted results. Redaction removes report labels such as filenames, column names, group values, paths and input hashes. It does not hide command arguments, amounts, counts, ranges or other statistics. Even one group total can identify someone. Review the figures before sharing them.

If you run a tool without redaction, the output can contain original labels, hashes and detailed errors. A requested report stays in the location you choose. The tools create new reports only and leave the original files in place.

## Retention and contact

The developer receives no copy of your files, reports or conversations through these skills. The package has no analytics or developer-operated storage. The host handles conversations, tool results, logs and any separate uploads under your account settings, organization policies and its own privacy terms. Local copies and backups remain under your control or your storage provider's retention settings.

For questions, contact the maintainer through the Check My Totals issue tracker on GitHub. Issues are public. Keep private records, credentials, file paths and report contents out of your request.
