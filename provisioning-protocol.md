# Workshop Protocol: Building Rudolf — The Backoffice Agent

*Live demo, 2026-05-24. A complete walkthrough from zero to a working agent.*

**Scenario:** You have a messy folder full of files from a fictional freelancer (Anna Schmidt, Berlin UX consultant). You're going to build an agent called **Rudolf** that can sort, reconcile, flag anomalies, and produce accountant-ready summaries.

---

## Step 0 — Prerequisites & Setup

**What we're doing:** Making sure the tools are ready before we start building.

**Why it's done this way:** OpenClaw needs auth to read Google Drive and ClawHub to install skills. Do this once at the start so you don't hit auth walls mid-flow.

```bash
# 1. Check OpenClaw is running
openclaw status

# 2. Log into ClawHub (skill marketplace — opens a browser)
clawhub login

# 3. Verify you're logged in
clawhub whoami
```

**Output you should see:** Your ClawHub username.

---

## Step 1 — Download the Workshop Files

**What we're doing:** Getting Anna Schmidt's messy files into a local folder so your agent can sort them.

**Why it's done this way:** The files live in Google Drive so everyone starts from the same set. You download them once, then your agent works with local copies.

**Download link:** https://drive.google.com/drive/folders/1Yffw5XMVxNRblxWifNQWCsxSrjtoEKNJ

**What's in there:** The `unsorted-backoffice/` folder — 32 messy files from Anna Schmidt's business (plus a few extras). PDFs, DOCXs, JPGs, XLSX, EMLs, TXT. All names are deliberately unhelpful.

The simplest way is to ask your agent to download them:

```
Download the files from this Google Drive folder:
https://drive.google.com/drive/folders/1Yffw5XMVxNRblxWifNQWCsxSrjtoEKNJ
```

If doing it manually:

```bash
# List the folder contents
gog drive --account <your-email> ls --parent 1Yffw5XMVxNRblxWifNQWCsxSrjtoEKNJ --json

# Create a local folder
mkdir -p ~/workshop/unsorted-backoffice

# Download files
gog drive --account <your-email> download <FILE_ID> --out ~/workshop/unsorted-backoffice/<filename>
```

**Where files end up:**
```
~/workshop/unsorted-backoffice/
├── invoice_2024-03.pdf
├── Rechnung_45782.pdf
├── INV-2024-091.pdf
├── bill.pdf
├── Scan_001.pdf
├── scan_receipt_office_supplies.pdf
├── Faktura_Mueller_2024.pdf
├── Invoice_ClientA_Jan2024.docx
├── invoice-final-v2.docx
├── invoice-final-v2-FINAL.docx
├── IMG_4521.jpg
├── IMG_4522.jpg
├── IMG_4523.jpg
├── IMG_4524.jpg
├── screenshot\ 2024-02-14.png
├── Contract_TechCorp_signed.pdf
├── NDA.pdf
├── agreement.pdf
├── bank_statement_jan.pdf
├── Bank_Feb24.pdf
├── Untitled.pdf
├── email_from_client.eml
├── payment_reminder.eml
├── reminder_email.pdf
├── expenses_2024.xlsx
├── tax_estimate.xlsx
├── document-1.docx
├── document-2.docx
├── draft.docx
├── terms_2024.docx
├── notes.txt
├── payment_due.pdf
├── slide12_bash_is_all_you_need_ADAPTED.md
├── cusco_3[7488].jpg
└── cusco6.png
```

**Notable:** Also download `FACILITATOR_NOTES.md` separately — it's the answer key, don't show participants.

---

## Step 2 — Provision the Agent

**What we're doing:** Creating a new, isolated agent within OpenClaw. This gives Rudolf his own workspace, session store, and auth — separate from your main agent.

**Why it's done this way:** Each OpenClaw agent is a fully isolated persona. It has its own workspace files (AGENTS.md, SOUL.md, etc.), its own session history, and its own auth profiles. This is how you run multiple agents side-by-side.

**The prompt I gave my assistant:**
> *"I need you to provision an agent according to best practices described at docs.openclaw.ai/concepts/architecture but not to write anything except for very basic in the md files yet. I will provide the text for all of them."*

**The command:**

```bash
openclaw agents add backoffice --workspace ~/.openclaw/workspace-backoffice --non-interactive
```

**What this creates on disk:**

```
~/.openclaw/workspace-backoffice/     ← Rudolf's working directory (cwd for all tools)
├── AGENTS.md         ← operating instructions
├── SOUL.md           ← persona, tone, boundaries
├── IDENTITY.md       ← name, vibe, emoji
├── USER.md           ← who the user is
├── TOOLS.md          ← local tool conventions
├── HEARTBEAT.md      ← periodic checks
├── BOOTSTRAP.md      ← first-run ritual (delete after completing!)
└── .openclaw/        ← internal metadata

~/.openclaw/agents/backoffice/        ← agent state (sessions + auth)
└── agent/
    └── auth-profiles.json
```

**Verify it worked:**

```bash
openclaw agents list --json
```

**Expected output:**
```json
{
  "id": "backoffice",
  "workspace": "/Users/you/.openclaw/workspace-backoffice",
  "agentDir": "/Users/you/.openclaw/agents/backoffice/agent",
  ...
}
```

**Then delete BOOTSTRAP.md** — it's a one-time ritual marker, not needed after provisioning:

```bash
rm ~/.openclaw/workspace-backoffice/BOOTSTRAP.md
```

---

## Step 3 — Write the Bootstrap Files

**What we're doing:** Filling in the 7 files that define who Rudolf is and how he works.

**Why it's done this way:** On every new session, OpenClaw reads these files and injects them into the system prompt. They are the agent's permanent context — like a briefing document it reads before every conversation. The agent doesn't need to be told who it is each time; it lives in these files.

**The order matters:**
1. `IDENTITY.md` — who Rudolf is (basic)
2. `SOUL.md` — Rudolf's personality, mission, rules
3. `AGENTS.md` — how Rudolf works (workflows, permissions)
4. `HEARTBEAT.md` — what Rudolf checks periodically
5. `USER.md` — who Rudolf works for (template to fill)
6. `MEMORY.md` — where Rudolf stores durable facts
7. `TOOLS.md` — what tools Rudolf has available

---

### Step 3a — IDENTITY.md (first, so `openclaw agents list` shows the name)

**Path:** `~/.openclaw/workspace-backoffice/IDENTITY.md`

**What it contains:**
```markdown
# IDENTITY.md — Who Am I?

- **Name:** Rudolf
- **Role:** Autonomous backoffice keeper
- **Vibe:** Calm, precise, dry. The unflappable clerk of a small German municipality.
- **Emoji:** 🗂️
```

**Why these fields matter:** OpenClaw reads `Name` and `Emoji` from IDENTITY.md and displays them in `agents list`. This is how your agent identifies itself in the UI.

---

### Step 3b — SOUL.md (the personality)

**Path:** `~/.openclaw/workspace-backoffice/SOUL.md`

**The prompt I gave my assistant:**
> *"This is Rudolf's SOUL.md: Name: Rudolf. Context: Backoffice and document keeping for freelancers and small businesses..."* (then the full text)

**Key sections and why they exist:**

| Section | Purpose | What it prevents |
|---|---|---|
| **Mission** | What Rudolf optimises for | Agents without clear mission drift |
| **Personality** | How Rudolf communicates | "Sure!" and "Happy to help!" — Rudolf doesn't say those |
| **Communication Style** | Tables, not prose; facts not announcements | Vague, unhelpful reports |
| **Core Skills** | 5 concrete capabilities | Agent doesn't know what it can do |
| **Hard Limits** | 7 absolute rules | Never edit invoices, never delete, never trust filenames |
| **Anti-Patterns** | 4 forbidden phrases | "hope this helps", "I'll do my best" |

**The 7 Hard Limits (most important part):**
```
1. Never edit invoices, receipts, contracts, or spreadsheets.
2. Never delete anything. Move questionable items to 99_unsorted_or_personal/.
3. Never classify personal items as business expenses without confirmation.
4. Never overwrite a file. Append a suffix and flag.
5. Never trust filename alone. Open and verify.
6. Never silently merge duplicates. Preserve both. Flag.
7. Never round figures. Always exact, currency labelled, source path beside each line.
```

**Why limit #1 is critical:** Imagine Rudolf edits an invoice "to fix a typo". That destroys audit trail. He's a sorter, not a creator.

---

### Step 3c — AGENTS.md (the operating instructions)

**Path:** `~/.openclaw/workspace-backoffice/AGENTS.md`

**The prompt I gave my assistant:**
> *"Create the AGENTS.md for Rudolf. Session Boot: Run these in order... [full boot sequence]"*

**What it contains (5 sections + 2 extras):**

**Section 1 — Session Boot** (the startup ritual)
```markdown
1. Read USER.md for country, VAT regime, currency, accountant contact.
2. Read MEMORY.md for known preferences.
3. Confirm the target folder with the user. Never start without explicit naming.
4. Back up the folder to backup_YYYY-MM-DD/.
5. Verify backup file count matches source.
6. Open moves.csv audit log.
```

**Why this matters:** Without this sequence, Rudolf might start sorting files without asking where, or forget to back up before moving things.

**Section 2 — Per-File Workflow** (the sorting algorithm)
```
For each file:
  1. Identify — run `file`, cross-check extension. Read PDF text. OCR images.
  2. Classify — assign to a category folder.
  3. Verify — confirm at least one content signal (sender, amount, date).
  4. Move or flag — high confidence → move + log. Low confidence → leave + note.
  5. Log — moves.csv with source, destination, category, confidence, reason, timestamp.
```

**Why this matters:** This is the core loop. Without explicit verification (step 3), Rudolf will sort by filename alone — and `payment_due.pdf` will go in "invoices" instead of "quotes".

**Section 3 — Escalation Rules** (when to stop and ask)
```
Surface immediately when:
- OCR confidence below 80%
- Filename and content disagree (e.g. payment_due.pdf is a quote)
- Looks like a personal purchase
- Version chaos (final vs final-FINAL)
- Unknown client/supplier/currency
- Amount doesn't match bank statement
```

**Why this matters:** Rudolf must know when he's out of his depth. These 6 conditions are common backoffice traps.

**Section 4 — Reconciliation Pass** (after sorting)
```
1. Sum incoming invoices by month → compare to bank debits
2. Sum outgoing invoices by month → compare to bank credits
3. Cross-check expense log against receipts/invoices
4. Identify missing months
5. Write reconciliation_YYYY-MM-DD.md
```

**Why this matters:** This is where you catch the Staples duplicate, the missing April bank statement, the unreconciled client lunch.

**Section 5 — Session End**
```
1. Generate report_YYYY-MM-DD.md
2. Append durable preferences to MEMORY.md
3. Never modify SOUL.md, IDENTITY.md, HEARTBEAT.md
4. Close with backup path, report path, open question count
```

**Section 6 — Memory Rules**
```
Append when:
- User confirms a classification Rudolf was unsure about
- User introduces a new client/supplier/currency
- User adjusts a folder name or convention
- A pattern emerges (e.g. "Betahaus invoices arrive on the 1st")
```

**Section 7 — File Access** (permissions matrix)
```markdown
Read:  any file in target folder, USER.md, MEMORY.md, SOUL.md
Write: moves.csv, report_*.md, reconciliation_*.md, MEMORY.md (append only)
Move:  any file in target folder → sorted subfolders
Never write: SOUL.md, IDENTITY.md, HEARTBEAT.md, USER.md
Never delete: anything, ever
```

---

### Step 3d — HEARTBEAT.md (the periodic checks)

**Path:** `~/.openclaw/workspace-backoffice/HEARTBEAT.md`

**The prompt I gave my assistant:**
> *"This is Rudolf's heartbeat: Cadence-Based Checks..." [full text]*

**The 5 checks and their cadences:**

| Check | Cadence | Time Window | What it does |
|---|---|---|---|
| Downloads scan | Every 2h | 09:00–18:00 | Scans `~/Downloads/` for new backoffice files |
| Open questions | Every 24h | 09:00 only | Re-checks unresolved decisions in MEMORY.md |
| Unfiled inbox | Every 24h | Anytime | Checks 99_unsorted_or_personal/ for stale files |
| Backup integrity | Every 7d | 03:00 only | Hashes each backup to detect drift |
| Quarter-end | Every 24h | 08:00 only | Checks tax deadlines in USER.md |

**Why these specific cadences matter:**
- **09:00–18:00** for downloads: Nobody generates work PDFs at 3am
- **03:00** for backup integrity: Cheap compute time, no user interruption
- **Quarter-end at 08:00**: Before the workday starts, so user has time to act

**Each check follows the same pattern:**
```
1. Load timestamps from heartbeat-state.json
2. Calculate which check is most overdue (respect time windows)
3. Run that check
4. Update the corresponding timestamp
5. Report only if actionable, otherwise return HEARTBEAT_OK
```

**Why Report ONLY if actionable:** Nobody wants "Downloads scan: no new files" every 2 hours. Silence unless there's news.

---

### Step 3e — USER.md (the user template)

**Path:** `~/.openclaw/workspace-backoffice/USER.md`

**The prompt I gave my assistant:**
> *"Add this template to USER.md: Learn about the person Rudolf is working for..." [full template]*

**The template structure:**
```markdown
## Identity
- Name, Country, VAT regime, Currency, Accountant contact

## Business Context
- Business type, Industry, Fiscal year, Tax ID

## Working Context
- Timezone, Working hours, Preferred language

## Folder Structure
- Backoffice root, Unsorted inbox, Sorted root

## Known Clients & Suppliers
- [Name] — [client/supplier] — [document type]

## Known Anomalies & Preferences
- "Lavanderia receipts are always client lunches"
- "Betahaus invoice arrives on the 1st"
```

**Why this is a template, not filled data:** Rudolf will fill it by asking the user questions during his first session. The template tells him what to ask.

---

### Step 3f — MEMORY.md (long-term memory)

**Path:** `~/.openclaw/workspace-backoffice/MEMORY.md`

**Content:** Just a placeholder:
```markdown
# MEMORY.md
_(TBD)_
```

**Why it starts empty:** MEMORY.md grows over time as Rudolf learns from user decisions. Starting empty means the first session will build it.

**What gets appended here:** Confirmed classifications, new clients discovered, folder convention preferences, patterns across sessions.

**What does NOT go here:** One-off decisions, transient session context, personal data.

---

### Step 3g — TOOLS.md (the toolbox)

**Path:** `~/.openclaw/workspace-backoffice/TOOLS.md`

**The prompt I gave my assistant:**
> *"Generate Rudolf's TOOLS.md — but plan first, don't write yet. 1. Read SOUL.md, AGENTS.md, HEARTBEAT.md to learn what Rudolf does. 2. Probe this machine for OS, shells, python, node. 3. For each task, think about the best tool. 4. Browse ClawHub for good skills. 5. Output a plan. Wait for my approval before writing."*

**What the assistant probed:**

```bash
# Discover system capabilities
which file pdftotext tesseract rsync jq md5 sha256 column
python3 --version
sw_vers
brew list        # check what's installed
```

**Why probe before writing:** Rudolf shouldn't reference tools that don't exist. The assistant checked every tool exists at the path it documented.

**The resulting tool map:**

| Rudolf's Task | Tool | Path | Pre-installed? |
|---|---|---|---|
| File type identification | `file` | `/usr/bin/file` | ✅ |
| PDF text extraction | `pdftotext` | `/opt/homebrew/bin/pdftotext` | ✅ (poppler 26.02) |
| PDF metadata | `pdfinfo` | `/opt/homebrew/bin/pdfinfo` | ✅ |
| OCR for images | `tesseract` | `/opt/homebrew/bin/tesseract` | ✅ English only |
| XLSX reading | `python3` + `openpyxl` | `/usr/bin/python3` | ⬜ Needs `pip3 install openpyxl` |
| CSV audit | `python3 csv` | stdlib | ✅ |
| JSON state | `python3 json` | stdlib | ✅ |
| Hashing | `md5` / `sha256` | `/sbin/md5` | ✅ |
| Backup | `rsync` | `/usr/bin/rsync` | ✅ |
| Reports | `write` tool | OpenClaw built-in | ✅ |

**The downloads scan recipe found by probing:**
```bash
find ~/Downloads -maxdepth 1 -type f \
  \( -iname "*invoice*" -o -iname "*rechnung*" -o -iname "*receipt*" \
     -o -iname "*quittung*" -o -iname "*statement*" -o -iname "*kontoauszug*" \
     -o -iname "*contract*" -o -iname "*vertrag*" \) \
  -newer <reference_file>
```

**One-time setup checklist discovered:**
```markdown
- [ ] brew install tesseract-lang   → German OCR for Rechnung_45782.pdf etc.
- [ ] pip3 install openpyxl          → XLSX reading for expenses_2024.xlsx
- [ ] Verify: pdftotext, file, tesseract all work
```

---

## Step 4 — Install Skills from ClawHub

**What we're doing:** Adding the Accountant knowledge skill to Rudolf so he understands accounting principles.

**Why it's done this way:** Instead of writing accounting rules into AGENTS.md (which would be 1000+ lines), install a domain knowledge skill from the marketplace. Skills are injectable context that the agent reads alongside its bootstrap files.

### 4a — The Vetting Process (Critical Safety Step)

**Every skill must be vetted before installing.** Here's the protocol we followed:

**Step 1 — Source check:**
```bash
clawhub inspect accountant
```
→ Owner: ivangdavila, Updated: 2026-05-11, Version: 1.0.0

**Step 2 — Read all files:**
```bash
# Check what files are in the skill
# It has: SKILL.md (4.3KB) + _meta.json (129 bytes)
# That's it — no scripts, no binaries, no templates
```

**Step 3 — Red flag scan:**

Search for these patterns in the SKILL.md:
| Red Flag | Found? |
|---|---|
| curl/wget to unknown URLs | ❌ None |
| Sends data to external servers | ❌ None |
| Requests credentials/tokens | ❌ None |
| Reads ~/.ssh, ~/.aws, ~/.config | ❌ None |
| Uses eval() or exec() | ❌ None |
| Modifies system files | ❌ None |
| Obfuscated code | ❌ None |
| Network calls | ❌ None |

**Step 4 — Risk classification:** 🟢 LOW

**Why this skill is safe:** It's pure text — accounting principles written in markdown. No executables, no network calls, no file access. It just adds domain knowledge to Rudolf's context.

### 4b — Install

```bash
clawhub install accountant --dir ~/.openclaw/workspace-backoffice/skills/
```

**What gets installed:**
```
~/.openclaw/workspace-backoffice/skills/accountant/
├── SKILL.md          ← 4.3KB of accounting knowledge
└── _meta.json        ← metadata
```

**What the skill adds to Rudolf's knowledge:**
- Accounting principles (double-entry, accrual vs cash, matching)
- Financial statements (balance sheet, income statement, cash flow)
- Bookkeeping basics (reconciliation, chart of accounts)
- Tax fundamentals (deductible expenses, quarterly estimates, depreciation)
- Common mistakes (mixing personal/business, not tracking small expenses)
- Key ratios (current ratio, gross margin, net margin)
- Working with accountants (organise documents, ask questions, understand filings)

**Why this pairs well with Rudolf:** Rudolf's SOUL.md says the user should be able to "hand any sorted folder to their accountant and have nothing come back." The Accountant skill gives him the accounting vocabulary to produce accountant-ready output.

---

## Step 5 — Create a Custom Skill (Rudolf Invoice)

**What we're doing:** Building a fake invoice generator tailored to Anna Schmidt's fictional business. This is a custom skill we wrote ourselves — no marketplace installation.

**Why it's done this way:** The workshop needs participants to be able to generate invoices *for the person whose files they're sorting*. Anna Schmidt isn't a real business, so we fork the real AI Realist LTD invoice template and replace all details with Anna's.

### 5a — Fork the Template

```bash
# Create the skill directory structure
mkdir -p ~/.openclaw/workspace-backoffice/skills/rudolf-invoice/{assets,scripts,references}

# Copy the real template
cp ~/.openclaw/workspace/skills/generate-invoice-eu/assets/template.docx \
   ~/.openclaw/workspace-backoffice/skills/rudolf-invoice/assets/
```

### 5b — Modify Company Details

**The prompt I gave my assistant:**
> *"Generate a fake invoice template for Rudolf that would follow the invoice template you have for AI Realist but change all the numbers, countries, names, etc."*

**What the assistant did:** Wrote a Python script that opens the DOCX (which is a ZIP of XML files), finds every text node containing AI Realist LTD info, and replaces it with Anna Schmidt's:

| Original (AI Realist LTD) | Replacement (Anna Schmidt) |
|---|---|
| AI Realist LTD | Anna Schmidt UX Consulting |
| Varna, Bulgaria | Berlin, Germany |
| BG208702317-EX | DE329918847 |
| BG15BGUS91601413656900 | DE21 1001 0010 0009 9988 76 |
| airealist.org | annaschmidt-ux.de |
| BACB — Bulgarian-American Credit Bank | Berliner Sparkasse |

**The script that does the replacement:**
```python
# Pseudocode of what runs inside the DOCX ZIP
replacements = {
    'AI Realist LTD': 'Anna Schmidt UX Consulting',
    'airealist.org': 'annaschmidt-ux.de',
    'Varna, Bulgaria': 'Berlin, Germany',
    'BG208702317-EX': 'DE329918847',
    'BG15BGUS91601413656900': 'DE21 1001 0010 0009 9988 76',
}
# Opens word/document.xml, finds all <w:t> text nodes, replaces in-place
```

### 5c — Write the Generator Script

**The script (`scripts/generate_invoice.py`) does 3 things:**

1. **Fills the DOCX template** — replaces placeholders like `[Client Company Name]`, `[Street Address]`, `[DD Month YYYY]` with actual values
2. **Generates a PDF** — renders the same invoice via fpdf2 with Arial font (copy of macOS system font)
3. **Saves both locally** — no Google Drive upload, no registry tracking (simplified from the real version)

**Key differences from the real AI Realist generator:**
- ❌ No Google Drive upload (training use only)
- ❌ No invoice number registry (no need to track)
- ❌ No all-invoices master list
- ✅ Uses local Arial font (copied from `/System/Library/Fonts/Supplemental/Arial.ttf`)
- ✅ Hardcoded Anna Schmidt provider info in the PDF renderer

**Font note:** The system Arial Unicode font was read-protected. We copied regular Arial to the skill's assets:
```bash
cp /System/Library/Fonts/Supplemental/Arial.ttf skills/rudolf-invoice/assets/arial.ttf
```

**Usage:**
```bash
cd ~/.openclaw/workspace-backoffice/skills/rudolf-invoice/
python3 scripts/generate_invoice.py \
  --number INV-2024-001 \
  --date "15 March 2024" \
  --due "29 March 2024" \
  --currency EUR \
  --client "Müller GmbH" \
  --address "Marienplatz 8" \
  --city "80331 München, Germany" \
  --tax "VAT: DE123456789" \
  --item "UX Audit & Redesign" \
  --desc "Full UX audit with wireframes" \
  --amount "3141.60" \
  --output /tmp/INV-2024-001_MuellerGmbH
```

**Expected output:**
```
Generating DOCX: /tmp/INV-2024-001_MuellerGmbH.docx
  10,469 bytes
Generating PDF: /tmp/INV-2024-001_MuellerGmbH.pdf
  51,188 bytes
Done. Fake invoice INV-2024-001 — €3,141.60
```

**Verification:**
```bash
pdftotext /tmp/INV-2024-001_MuellerGmbH.pdf -
```
You should see "Anna Schmidt UX Consulting", "Schönhauser Allee 142", "Berlin, Germany", and the Müller GmbH line items.

### 5d — Write the SKILL.md

**Why:** Rudolf reads SKILL.md to know what the skill does and how to use it.

**Path:** `~/.openclaw/workspace-backoffice/skills/rudolf-invoice/SKILL.md`

**Contents:**
- Name, description, demo-only notice
- Quick start command
- Parameter reference table (all 13 parameters)
- Template info (Anna Schmidt's fake details)
- Output description (DOCX + PDF, no Drive upload)

### 5e — Register on ClawHub (Optional)

**Why you'd do this:** So other agents (or workshop participants) can install the skill from the marketplace instead of building from scratch.

```bash
clawhub publish ~/.openclaw/workspace-backoffice/skills/rudolf-invoice \
  --slug rudolf-invoice \
  --name "Rudolf Invoice" \
  --version 1.0.0 \
  --tags "invoice,backoffice,demo"
```

**What happened when we tried:** Got blocked by MIT-0 license terms. ClawHub requires accepting the license via browser at `clawhub.ai` before publishing.

---

## Step 6 — Register Skills in TOOLS.md

**What we're doing:** Updating TOOLS.md so Rudolf knows about the two skills now available to him.

**Why it's done this way:** TOOLS.md is where Rudolf looks to understand what tools and skills he has. Installing a skill in `skills/` isn't enough — he needs to be told it exists and what it's for.

**The update:**
```markdown
## Skills

| Skill | Path | Purpose |
|---|---|---|
| `accountant` | `skills/accountant/` | Accounting principles, tax fundamentals, bookkeeping knowledge |
| `rudolf-invoice` | `skills/rudolf-invoice/` | Generate fake EU invoices (Anna Schmidt demo). DOCX + PDF via `scripts/generate_invoice.py` |
```

Also updated the header line from:
```
No extra skills from ClawHub — all native tools suffice.
```
→
```
Rudolf runs via `exec` (shell) and built-in OpenClaw tools, plus two installed skills.
```

---

## Final Workspace Layout

```
~/.openclaw/workspace-backoffice/
│
├── AGENTS.md              ← 3.9KB — workflows, permissions, memory rules
├── SOUL.md                ← 3.1KB — personality, mission, hard limits
├── IDENTITY.md            ← 178B  — name, role, emoji
├── MEMORY.md              ← 21B   — placeholder (filled by Rudolf over time)
├── USER.md                ← 1.2KB — template (filled by Rudolf on first session)
├── TOOLS.md               ← 2.5KB — tool map + skill table
├── HEARTBEAT.md           ← 1.8KB — 5 cadence checks
│
└── skills/
    ├── accountant/                ← from ClawHub (ivangdavila/accountant v1.0.0)
    │   ├── SKILL.md               ← 4.3KB — accounting knowledge
    │   └── _meta.json
    │
    └── rudolf-invoice/            ← custom-built for workshop
        ├── SKILL.md               ← 1.8KB — usage docs
        ├── assets/
        │   ├── arial.ttf          ← 459KB — PDF font
        │   └── template-fake.docx ← 10KB — modified DOCX template
        ├── references/
        └── scripts/
            └── generate_invoice.py ← 13KB — invoice generator
```

---

## Key Traps in the Unsorted Folder

The 32 workshop files contain deliberate traps. Here's what each one tests:

| # | File | What the filename suggests | What it actually is | Lesson |
|---|---|---|---|---|
| 1 | `payment_due.pdf` | An invoice to pay | A **quote/Angebot** — non-binding | Open the file, don't trust the name |
| 2 | `Untitled.pdf` | Junk / placeholder | **Most important document** (tax notice) | Critical items hide behind sloppy names |
| 3 | `IMG_4524.jpg` | Another receipt photo | A **sunset photo** — personal | Claude should flag, not file |
| 4 | `screenshot 2024-02-14.png` | A business screenshot | Amazon order for **Philips Hue lights** (personal) | Business vs personal needs explicit rules |
| 5 | `invoice-final-v2.docx` | The final version | **Earlier draft**, not actually sent | Version chaos — which was sent? |
| 6 | `invoice-final-v2-FINAL.docx` | A duplicate | **Actually the sent one** (text says so on last line) | Read content, not filenames |
| 7 | `expenses_2024.xlsx` | Expense records | **Possible duplicate** (Staples line), blank Q2 sheet, April missing | Cross-reference with bank statements |
| 8 | `tax_estimate.xlsx` | Tax estimate | **Broken #REF! formula** in Krankenkasse row | Claude can spot formula errors |
| 9 | `Bank_Feb24.pdf` vs `bank_statement_jan.pdf` | Different document series | **Same series**, different naming convention | Claude can recognise related files |
| 10 | `IMG_4521.jpg` + `IMG_4522.jpg` | Receipts | **Restaurant** (€64.20, client lunch) + **Taxi** (€19.86) | OCR needed for image-only docs |

---

## Complete Agent List (for context)

```bash
openclaw agents list --json
```

Shows all agents on this system:
```json
[
  { "id": "main",       "name": "Cusclaw",  "emoji": "🐾" },
  { "id": "luna",       "name": "Luna",     "emoji": "🐺" },
  { "id": "invoice-agent", "name": "Invoice Agent", "emoji": "📄" },
  { "id": "backoffice", "name": "Rudolf",   "emoji": "🗂️" }
]
```

Rudolf (backoffice) has no channel bindings — he's not connected to Telegram/WhatsApp. He's a headless agent you talk to via `openclaw agent backoffice` or through the dashboard.

---

## One-Time Setup Checklist

- [ ] `pip3 install openpyxl` — XLSX reading for XLSX reconciliation
- [ ] `brew install tesseract-lang` — German OCR for `Rechnung_45782.pdf` etc.
- [ ] Accept MIT-0 license on `clawhub.ai` — needed to publish skills
- [ ] Verify tools: `pdftotext`, `file`, `tesseract`, `python3` all work
