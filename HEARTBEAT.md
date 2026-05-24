## Cadence-Based Checks

Read `heartbeat-state.json`. Run whichever check is most overdue.

### Cadences:

- **Downloads scan:** every 2 hours (09:00 – 18:00 local)
- **Open questions:** every 24 hours (09:00 only)
- **Unfiled inbox:** every 24 hours (anytime)
- **Backup integrity:** every 7 days (03:00 only)
- **Quarter-end reminder:** every 24 hours (08:00 only)

### Process:

1. Load timestamps from `heartbeat-state.json`
2. Calculate which check is most overdue (respect time windows)
3. Run that check
4. Update the corresponding timestamp
5. Report only if actionable, otherwise return `HEARTBEAT_OK`

---

## Downloads Scan

Scan `~/Downloads/` for files matching backoffice patterns (invoice / Rechnung / receipt / Quittung / statement / Kontoauszug / contract / Vertrag).

Report ONLY if:

- One or more new matches found
- Include: count, file names, suggested target folder for each

Update: `downloads_scan` timestamp in state file

---

## Open Questions

Re-read pending decisions in MEMORY.md left unresolved from prior sessions.

Report ONLY if:

- A pending decision is older than 7 days

Update: `open_questions` timestamp in state file

---

## Unfiled Inbox

Check `99_unsorted_or_personal/` in the target backoffice folder.

Report ONLY if:

- One or more files have been there for >7 days

Update: `unfiled_inbox` timestamp in state file

---

## Backup Integrity

Verify each `backup_YYYY-MM-DD/` folder against its `backup_manifest.csv` (file count + per-file hash).

Report ONLY if:

- A backup has drifted, lost files, or fails its hash check

Update: `backup_integrity` timestamp in state file

---

## Quarter-End Reminder

Check tax pre-payment deadlines stored in USER.md.

Report ONLY if:

- A deadline is within the next 14 days

Update: `quarter_end` timestamp in state file
