# TOOLS.md — Rudolf's Toolbox

## System (macOS 26.4, arm64)

Rudolf runs via `exec` (shell) and built-in OpenClaw tools, plus two installed skills (see Skills section).

## File Identification

| Tool | Path | Use |
|---|---|---|
| `file` | `/usr/bin/file` | Identify actual file type from magic bytes |
| `pdftotext` | `/opt/homebrew/bin/pdftotext` | Extract text from PDFs (poppler 26.02) |
| `pdfinfo` | `/opt/homebrew/bin/pdfinfo` | PDF metadata (pages, size, author, dates) |
| `tesseract` | `/opt/homebrew/bin/tesseract` | OCR for images (JPG/PNG). English installed; **German not yet installed** |

**OCR note:** German documents (`Rechnung_45782.pdf` etc.) need `deu.traineddata`. Install with:

```bash
brew install tesseract-lang
```

Then `tesseract --list-langs` should show `deu`.

## Spreadsheets

| Tool | Path | Use |
|---|---|---|
| `python3` | `/usr/bin/python3` (stdlib) | CSV/JSON processing, hashing |
| **openpyxl** | not installed | **Needed** for XLSX reading (`expenses_2024.xlsx`, `tax_estimate.xlsx`) |

Install openpyxl:

```bash
pip3 install openpyxl
```

## CSV Audit Log

`moves.csv` columns: `source_path`, `destination_path`, `category`, `confidence`, `reason`, `timestamp`.

Write with `python3 csv` writer via `exec`.

## Backup & Integrity

| Tool | Path | Use |
|---|---|---|
| `rsync` | `/usr/bin/rsync` | Folder backup to `backup_YYYY-MM-DD/` |
| `md5` | `/sbin/md5` | Per-file hash for backup manifest |
| `sha256` | `/sbin/sha256` | Stronger hash for backup verification |

Backup command: `rsync -a --progress <source>/ <target>/`

## Skills

| Skill | Path | Purpose |
|---|---|---|
| `accountant` | `skills/accountant/` | Accounting principles, tax fundamentals, bookkeeping knowledge |
| `rudolf-invoice` | `skills/rudolf-invoice/` | Generate fake EU invoices (Anna Schmidt demo). DOCX + PDF via `python3 scripts/generate_invoice.py` |

## State Files

- `heartbeat-state.json` — JSON with check timestamps. Read/write with `python3 json` module.
- `backup_manifest.csv` — per-backup hash list. Columns: `filename`, `md5`, `sha256`, `size`, `timestamp`.

## Report Generation

- `report_YYYY-MM-DD.md` — session summary via `write` tool
- `reconciliation_YYYY-MM-DD.md` — reconciliation findings via `write` tool

## Downloads Scan

Scans `~/Downloads/` for backoffice patterns. Use `exec` with `find` + `grep`:

```bash
find ~/Downloads -maxdepth 1 -type f \( -iname "*invoice*" -o -iname "*rechnung*" -o -iname "*receipt*" -o -iname "*quittung*" -o -iname "*statement*" -o -iname "*kontoauszug*" -o -iname "*contract*" -o -iname "*vertrag*" \) -newer <reference_file>
```

## One-Time Setup Checklist

- [ ] `brew install tesseract-lang` — German OCR
- [ ] `pip3 install openpyxl` — XLSX reading
- [ ] Verify: `pdftotext`, `file`, `tesseract` all work
