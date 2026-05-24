#!/usr/bin/env python3
"""
Generate a fake EU invoice for Anna Schmidt's fictional business (training/demo).

Produces .docx (filled template) and .pdf via fpdf2.

Usage:
  generate_invoice.py \\
      --number INV-2024-001 --date "15 March 2024" --due "29 March 2024" \\
      --currency EUR --client "Müller GmbH" --address "Marienplatz 8" --city "80331 München, Germany" \\
      --tax "VAT: DE123456789" --item "UX Audit" --desc "Delivered March 2024" --amount "3141.60" \\
      --output /tmp/INV-2024-001_MuellerGmbH

Requires: fpdf2, python-docx, lxml
"""

import argparse, os, shutil, sys, tempfile
from pathlib import Path
from zipfile import ZipFile
from lxml import etree
from fpdf import FPDF

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "template-fake.docx"
FONT_PATH = str(Path(__file__).resolve().parent.parent / "assets" / "arial.ttf")
ACCENT = '\u20ac'
NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

# ═══════════════════════════════════════════════════════════════
# 1. DOCX filling
# ═══════════════════════════════════════════════════════════════

def replace_in_runs(elem, old, new):
    for t in elem.iter('{%s}t' % NS['w']):
        if t.text and old in t.text:
            t.text = t.text.replace(old, new)


def fill_docx(args, out_path):
    with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as tmp:
        shutil.copyfile(args.template, tmp.name)
        tmp_path = tmp.name

    with ZipFile(tmp_path, 'r') as zin:
        doc_xml = zin.read('word/document.xml')
    root = etree.fromstring(doc_xml)

    # Paragraph-level replacements
    for p in root.iter('{%s}p' % NS['w']):
        full = ''.join(t.text or '' for t in p.iter('{%s}t' % NS['w']))
        if '[INV-YYYY-NNN]' in full:
            replace_in_runs(p, '[INV-YYYY-NNN]', args.number)

    # Table cell replacements
    for tbl in root.findall('.//{%s}tbl' % NS['w']):
        for row in tbl.findall('{%s}tr' % NS['w']):
            for cell in row.findall('{%s}tc' % NS['w']):
                full = ''.join(t.text or '' for t in cell.iter('{%s}t' % NS['w']))
                for old, new in [
                    ('[INV-YYYY-NNN]', args.number),
                    ('[EUR / USD / GBP]', args.currency),
                    ('[Client Company Name]', args.client),
                    ('[Street Address]', args.address),
                    ('[City, Country]', args.city),
                    ('[Tax ID / VAT / PIN: XXXXXXXXX]', args.tax),
                    ('[Service / Product Title]', args.item),
                    ('[Brief description of the service delivered]', args.desc or ' '),
                ]:
                    if old in full:
                        replace_in_runs(cell, old, new)

                if '[DD Month YYYY]' in full:
                    count = 0
                    for t in cell.iter('{%s}t' % NS['w']):
                        if t.text and '[DD Month YYYY]' in t.text:
                            t.text = t.text.replace('[DD Month YYYY]', args.date if count == 0 else args.due)
                            count += 1

    # Second item row
    for tbl in root.findall('.//{%s}tbl' % NS['w']):
        for row in tbl.findall('{%s}tr' % NS['w']):
            row_text = ''.join(t.text or '' for t in row.iter('{%s}t' % NS['w']))
            if '[Additional item if needed]' in row_text or '[Delete this row if not required]' in row_text:
                if args.item2:
                    for cell in row.findall('{%s}tc' % NS['w']):
                        replace_in_runs(cell, '[Additional item if needed]', args.item2)
                        replace_in_runs(cell, '[Delete this row if not required]', args.desc2 or ' ')
                else:
                    for t in row.iter('{%s}t' % NS['w']):
                        if t.text:
                            t.text = ''
                break

    # Item amounts in table
    fmt = f'{ACCENT}{float(args.amount):,.2f}'
    for tbl in root.findall('.//{%s}tbl' % NS['w']):
        for row in tbl.findall('{%s}tr' % NS['w']):
            cells_text = [''.join(t.text or '' for t in c.iter('{%s}t' % NS['w'])) for c in row.findall('{%s}tc' % NS['w'])]
            joined = ' '.join(cells_text)
            if args.item in joined:
                for cell in row.findall('{%s}tc' % NS['w']):
                    for t in cell.iter('{%s}t' % NS['w']):
                        if t.text and t.text.strip() == f'{ACCENT}0.00':
                            t.text = fmt
            if args.item2 and args.item2 in joined:
                f2 = f'{ACCENT}{float(args.amount2):,.2f}'
                for cell in row.findall('{%s}tc' % NS['w']):
                    for t in cell.iter('{%s}t' % NS['w']):
                        if t.text and t.text.strip() == f'{ACCENT}0.00':
                            t.text = f2

    # Subtotal/VAT/Total
    total = float(args.amount)
    if args.item2 and args.amount2:
        total += float(args.amount2)
    total_fmt = f'{ACCENT}{total:,.2f}'
    for tbl in root.findall('.//{%s}tbl' % NS['w']):
        texts = [t.text.strip() if t.text else '' for t in tbl.iter('{%s}t' % NS['w'])]
        joined = ' '.join(texts)
        if 'Subtotal' in joined and 'TOTAL' in joined:
            for t in tbl.iter('{%s}t' % NS['w']):
                if t.text and t.text.strip() == f'{ACCENT}0.00':
                    parent = t.getparent()
                    row = None
                    while parent is not None:
                        if parent.tag == '{%s}tr' % NS['w']:
                            row = parent
                            break
                        parent = parent.getparent()
                    if row is not None:
                        row_texts = [rt.text.strip() if rt.text else '' for rt in row.iter('{%s}t' % NS['w'])]
                        row_joined = ' '.join(row_texts)
                        if 'VAT' not in row_joined:
                            t.text = total_fmt

    with ZipFile(tmp_path, 'r') as zin:
        with ZipFile(out_path, 'w') as zout:
            for item in zin.infolist():
                if item.filename == 'word/document.xml':
                    zout.writestr(item, etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True))
                else:
                    zout.writestr(item, zin.read(item.filename))
    os.unlink(tmp_path)
    return total


# ═══════════════════════════════════════════════════════════════
# 2. PDF generation
# ═══════════════════════════════════════════════════════════════

class InvoicePDF:
    def __init__(self, args, total):
        self.pdf = FPDF()
        self.pdf.add_page()
        self.pdf.add_font('Arial', '', FONT_PATH, uni=True)
        self.pdf.add_font('Arial', 'B', FONT_PATH, uni=True)
        self.pdf.set_auto_page_break(auto=True, margin=20)
        self.args = args
        self.total = total
        self.m = 12
        self.r = 200

    def _b(self, text, size=10, w=0):
        self.pdf.set_font('Arial', 'B', size)
        self.pdf.cell(w, 5, text)
        self.pdf.set_font('Arial', '', size)

    def _t(self, text, size=10, w=0):
        self.pdf.set_font('Arial', '', size)
        self.pdf.cell(w, 5, text)

    def _nl(self, h=5):
        self.pdf.ln(h)

    def _hr(self):
        self.pdf.set_line_width(0.3)
        self.pdf.line(self.m, self.pdf.get_y(), self.r, self.pdf.get_y())
        self._nl(4)

    def _l(self, label, value, lw=60, size=9):
        self._b(label, size, lw)
        self._t(value, size)
        self._nl()

    def render(self):
        a = self.args
        eur = ACCENT
        amt = f'{eur}{float(a.amount):,.2f}'
        total_s = f'{eur}{self.total:,.2f}'
        if a.item2:
            amt2 = f'{eur}{float(a.amount2):,.2f}'

        # Header
        self._b('Anna Schmidt UX Consulting', 14)
        self._nl()
        self._t('annaschmidt-ux.de', 9)
        self._nl(8)

        # Service Provider
        self._b('SERVICE PROVIDER', 9)
        self._nl(4)
        self._t('Anna Schmidt UX Consulting', 10)
        self._nl()
        self._t('Schönhauser Allee 142', 9)
        self._nl()
        self._t('10437 Berlin, Germany', 9)
        self._nl()
        self._t('Owner: Anna Schmidt', 9)
        self._nl()
        self._t('USt-IdNr: DE329918847', 9)
        self._nl(8)

        # Invoice header
        self._b('INVOICE', 11)
        self._nl(5)
        self._l('Invoice No.', a.number)
        self._l('Issue Date', a.date)
        self._l('Due Date', a.due)
        self._l('Currency', a.currency)
        self._nl(4)

        # Billed To
        self._b('BILLED TO', 9)
        self._nl(4)
        self._t(a.client, 10)
        self._nl()
        self._t(a.address, 9)
        self._nl()
        self._t(a.city, 9)
        self._nl()
        self._t(a.tax, 9)
        self._nl(8)

        # Items table header
        self._hr()
        self._b('DESCRIPTION', 9, 100)
        self._b('QTY', 9, 24)
        self._b('UNIT PRICE', 9, 38)
        self._b('AMOUNT', 9, 0)
        self._nl(6)
        self._hr()

        # First item row
        desc = a.item
        if a.desc:
            desc += '\n' + a.desc
        x0 = self.pdf.get_x()
        y0 = self.pdf.get_y()
        self.pdf.set_font('Arial', '', 9)
        self.pdf.multi_cell(100, 5, desc)
        y_after = self.pdf.get_y()
        self.pdf.set_xy(x0 + 100, y0)
        self._t('1', 9, 24)
        self._t(amt, 9, 38)
        self._t(amt, 9, 0)
        self.pdf.set_y(max(y_after, self.pdf.get_y()) + 2)

        if a.item2:
            desc2 = a.item2
            if a.desc2:
                desc2 += '\n' + a.desc2
            x0 = self.pdf.get_x()
            y0 = self.pdf.get_y()
            self.pdf.set_font('Arial', '', 9)
            self.pdf.multi_cell(100, 5, desc2)
            y_after = self.pdf.get_y()
            self.pdf.set_xy(x0 + 100, y0)
            self._t('1', 9, 24)
            self._t(amt2, 9, 38)
            self._t(amt2, 9, 0)
            self.pdf.set_y(max(y_after, self.pdf.get_y()) + 2)

        self._nl(2)
        self._hr()

        # Totals
        self.pdf.set_font('Arial', '', 9)
        self.pdf.cell(138, 5, '')
        self._b('Subtotal', 9, 25)
        self._t(total_s, 9)
        self._nl()
        self.pdf.cell(138, 5, '')
        self._b('VAT (0%)', 9, 25)
        self._t(f'{eur}0.00', 9)
        self._nl(6)
        self._hr()

        self.pdf.cell(138, 5, '')
        self._b('TOTAL DUE', 10, 25)
        self._b(total_s, 10)
        self._nl(10)

        # Bank details
        self._b('BANK TRANSFER DETAILS', 8)
        self._nl(4)
        self._t('Account Name:', 8, 30)
        self._t('Anna Schmidt', 8)
        self._nl()
        self._t('IBAN:', 8, 30)
        self._t('DE21 1001 0010 0009 9988 76', 8)
        self._nl()
        self._t('Bank:', 8, 30)
        self._t('Berliner Sparkasse', 8)
        self._nl(8)

        # VAT note
        self._b('VAT / TAX NOTE', 8)
        self._nl(4)
        self.pdf.set_font('Arial', '', 7)
        self.pdf.multi_cell(180, 3.5,
            'VAT exempt under the EU small enterprises scheme according to '
            'Article 284-292 of Directive 2006/112/EC.')
        self._nl(8)

        self._t(f'Please reference invoice number {a.number} when making payment.', 8)
        self._nl(4)

    def save(self, path):
        self.pdf.output(path)


# ═══════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════

def parse_args():
    p = argparse.ArgumentParser(description='Generate fake EU invoice (Rudolf demo)')
    p.add_argument('--template', default=str(TEMPLATE))
    p.add_argument('--number', required=True)
    p.add_argument('--date', required=True)
    p.add_argument('--due', required=True)
    p.add_argument('--currency', default='EUR')
    p.add_argument('--client', required=True)
    p.add_argument('--address', required=True)
    p.add_argument('--city', required=True)
    p.add_argument('--tax', required=True)
    p.add_argument('--item', required=True)
    p.add_argument('--desc', default='')
    p.add_argument('--amount', required=True)
    p.add_argument('--item2', default='')
    p.add_argument('--desc2', default='')
    p.add_argument('--amount2', default='')
    p.add_argument('--output', '-o', required=True)
    return p.parse_args()


def main():
    args = parse_args()
    base = args.output
    docx_path = f'{base}.docx'
    pdf_path = f'{base}.pdf'

    total = float(args.amount)
    if args.item2 and args.amount2:
        total += float(args.amount2)

    # Generate DOCX
    print(f'Generating DOCX: {docx_path}')
    fill_docx(args, docx_path)
    print(f'  {os.path.getsize(docx_path):,} bytes')

    # Generate PDF
    print(f'Generating PDF: {pdf_path}')
    ipdf = InvoicePDF(args, total)
    ipdf.render()
    ipdf.save(pdf_path)
    print(f'  {os.path.getsize(pdf_path):,} bytes')

    print(f'\nDone. Fake invoice {args.number} \u2014 {ACCENT}{total:,.2f}')
    print(f'DOCX: {docx_path}')
    print(f'PDF:  {pdf_path}')


if __name__ == '__main__':
    main()
