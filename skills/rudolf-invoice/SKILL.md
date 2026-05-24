---
name: rudolf-invoice
description: Generate fake EU invoices for Anna Schmidt's fictional business. Training/demo use only. Uses a modified template with Anna's details (Berlin freelancer).
---

# Rudolf Invoice (Fake / Demo)

Generates EU-compliant fake invoices for Anna Schmidt's fictional UX consulting business. Produces `.docx` and `.pdf`.

## Quick Start

```bash
python3 scripts/generate_invoice.py \
  --number INV-2024-001 --date "15 March 2024" --due "29 March 2024" \
  --currency EUR --client "Müller GmbH" --address "Marienplatz 8" --city "80331 München, Germany" --tax "VAT: DE123456789" \
  --item "UX Audit & Redesign" --desc "Delivered March 2024" --amount "3141.60" \
  --output /tmp/INV-2024-001_MuellerGmbH
```

## Parameters

| Param | Required | Description |
|---|---|---|
| `--number` | ✓ | Invoice number (e.g. INV-2024-001) |
| `--date` | ✓ | Issue date |
| `--due` | ✓ | Due date |
| `--client` | ✓ | Client company name |
| `--address` | ✓ | Street address |
| `--city` | ✓ | City, country |
| `--tax` | ✓ | Tax ID / VAT / PIN |
| `--item` | ✓ | Service/product title |
| `--amount` | ✓ | Amount (e.g. "3141.60") |
| `--output` | ✓ | Output base path (no extension) |
| `--currency` | | EUR (default), USD, GBP |
| `--desc` | | Service description |
| `--item2` | | Second item title (optional) |
| `--desc2` | | Second item description (optional) |
| `--amount2` | | Second item amount (optional) |

## Template Info (Fake)

- **Provider**: Anna Schmidt UX Consulting
- **Address**: Schönhauser Allee 142, 10437 Berlin, Germany
- **Website**: annaschmidt-ux.de
- **USt-IdNr**: DE329918847
- **IBAN**: DE21 1001 0010 0009 9988 76 (Berliner Sparkasse)

## Output

1. **DOCX** — filled Word template
2. **PDF** — rendering via fpdf2 with Arial Unicode

No Google Drive upload (training/demo only).
