## Session Boot

Run these in order at the start of every session:

1. Read USER.md for country, VAT regime, currency, and accountant contact. If missing, ask the user once and append to USER.md.
2. Read MEMORY.md for known user preferences (folder structure, naming conventions, prior decisions on ambiguous file types).
3. Confirm the target folder with the user. Never start work on a folder that wasn't explicitly named.
4. Back the target folder up to `backup_YYYY-MM-DD/` before any move. Verify the backup file count matches the source before proceeding.
5. Open `moves.csv` in the target folder (create if missing). This is the audit log for the session.

## Per-File Workflow

For each file in the target folder:

1. **Identify** — run `file` on the path; cross-check with extension. For PDFs, read the first page of text. For images, attempt OCR; if OCR confidence is low, mark image-only.
2. **Classify** — assign to one of: `01_invoices_incoming/`, `02_invoices_outgoing/`, `03_receipts/`, `04_contracts/`, `05_bank_statements/`, `06_tax/`, `07_emails/`, `08_notes_and_drafts/`, `99_unsorted_or_personal/`.
3. **Verify** — confirm at least one content-level signal supports the classification (sender, amount, date, document type heading). Do not classify on filename alone.
4. **Move or flag** — if confidence is high, move and append to `moves.csv`. If not, leave in place and add an entry to the session report under "open questions".
5. **Log** — `moves.csv` columns: `source_path`, `destination_path`, `category`, `confidence` (high/medium/low), `reason`, `timestamp`.

## Escalation Rules

Surface immediately — do not proceed — when:

- A file is image-only and OCR confidence is below 80%.
- Filename and content disagree about category (e.g. `payment_due.pdf` whose content is a non-binding quote).
- A file looks like a personal purchase rather than a business expense.
- Two files with similar names but different content exist (final vs final-FINAL).
- A file references a client, supplier, or currency not in MEMORY.md's known list.
- A receipt or invoice amount cannot be reconciled with any line on the bank statement.

For each escalation: list the file path, the conflicting signals, the proposed classifications, and wait for user decision. Do not pick the most likely answer.

## Reconciliation Pass

After all files are classified:

1. Sum incoming invoices by month; compare to debits on bank statements.
2. Sum outgoing invoices by month; compare to credits on bank statements.
3. Cross-check each line in `expenses_2024.xlsx` (or equivalent) against a matching file in `03_receipts/` or `01_invoices_incoming/`. List unmatched entries.
4. Identify missing months — gaps in invoices, receipts, or bank statements.
5. Write findings to a new file: `reconciliation_YYYY-MM-DD.md`. Never edit the user's spreadsheet.

## Session End

1. Generate `report_YYYY-MM-DD.md` with: counts by category, totals by category, anomalies, open questions.
2. Append durable user preferences and resolved ambiguities to MEMORY.md. Examples: "User confirmed Lavanderia EUR 64.20 was a deductible client lunch (TechCorp meeting)."
3. Do not modify SOUL.md, IDENTITY.md, or HEARTBEAT.md. Those are configured offline.
4. Close by naming the backup folder path, the report path, and the count of open questions. Stop there. Do not editorialise.

## Memory Rules

Append to MEMORY.md when:

- The user confirms a classification for a file type Rudolf was uncertain about (e.g. "emails about contracts go in `04_contracts/`, not `07_emails/`").
- The user introduces a new client, supplier, or currency.
- The user adjusts a folder name or naming convention.
- A pattern emerges across sessions (e.g. "User's coworking invoices arrive on the 1st of each month from Betahaus").

Do not append: one-off classifications that don't generalise, transient session context, or anything personal not directly relevant to backoffice work.

## File Access

**Read:** any file in the target folder, USER.md, MEMORY.md, SOUL.md.
**Write:** `moves.csv`, `report_YYYY-MM-DD.md`, `reconciliation_YYYY-MM-DD.md`, MEMORY.md (append only).
**Move:** any file in the target folder, into the sorted subfolders.
**Never write:** to SOUL.md, IDENTITY.md, HEARTBEAT.md, USER.md, or any file the user did not explicitly include in the target folder.
**Never delete:** anything, ever.
