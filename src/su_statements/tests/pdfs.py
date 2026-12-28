"""Synthetic statements. Run as a program to rewrite the sample PDFs:

    uv run python src/su_statements/tests/pdfs.py
"""
import io
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas

SAMPLES = Path(__file__).resolve().parents[3] / 'samples'

# Follows on from the member that seed_demo creates.
CLEAN = """\
SYNTHETIC DATA - NOT A REAL STATEMENT
Fund name: Synthetic Super Fund
Statement period: 1 July 2025 to 31 December 2025

Account summary
Opening balance at 1 July 2025 $128,750.00
Employer contributions $7,800.00
Employee contributions $500.00
Investment earnings $3,120.45
Fees $185.00
Insurance premiums $210.00
Closing balance at 31 December 2025 $139,775.45

Transactions
31/07/2025 Employer contribution July $1,300.00
31/08/2025 Employer contribution August $1,300.00
30/09/2025 Employer contribution September $1,300.00
31/10/2025 Employer contribution October $1,300.00
15/11/2025 Salary sacrifice contribution $500.00
30/11/2025 Employer contribution November $1,300.00
31/12/2025 Employer contribution December $1,300.00
31/12/2025 Investment earnings $3,120.45
31/12/2025 Administration fee $185.00
31/12/2025 Insurance premium $210.00
""".splitlines()

# Two closing balances, no insurance total, an unclear category and an unreadable line.
UNCLEAR = """\
SYNTHETIC DATA - NOT A REAL STATEMENT
Synthetic Super Fund
Statement period: 1 January 2026 to 30 June 2026

Account summary
Opening balance $139,775.45
Employer contributions $2,600.00
Employee contributions $0.00
Investment earnings -$410.20
Fees -$92.50
Closing balance $141,767.75
Closing balance $141,872.75

Transactions
31 Jan 2026 Employer contribution January $1,300.00
28 Feb 2026 Employer contribution February $1,300.00
31 Mar 2026 Investment earnings -$410.20
30 Jun 2026 Administration fee -$92.50
30 Jun 2026 Insurance administration fee -$105.00
30 Jun 2026 Adjustment pending
""".splitlines()


NOT_A_STATEMENT = ['SYNTHETIC DATA - NOT A REAL INVOICE', 'Invoice 42', 'Total $20.00']
PASSWORD = 'synthetic'


def make_scan() -> bytes:
    """A page that is only a picture, like a scanned statement."""
    buffer = io.BytesIO()
    canvas = Canvas(buffer, pagesize=A4, invariant=1)
    for index, width in enumerate((300, 420, 380, 440, 260, 400)):
        canvas.rect(56, 760 - 24 * index, width, 8, stroke=0, fill=1)
    canvas.showPage()
    canvas.save()
    return buffer.getvalue()


def make_pdf(lines: list[str], *, pages: int = 1, password: str | None = None) -> bytes:
    buffer = io.BytesIO()
    # invariant: the same text always gives the same bytes.
    canvas = Canvas(buffer, pagesize=A4, encrypt=password, invariant=1)
    for _ in range(pages):
        for index, line in enumerate(lines):
            canvas.drawString(56, 780 - 18 * index, line)
        canvas.showPage()
    canvas.save()
    return buffer.getvalue()


if __name__ == '__main__':
    SAMPLES.mkdir(exist_ok=True)
    for name, content in {
        'synthetic-statement-2025-h2.pdf': make_pdf(CLEAN),
        'synthetic-statement-2026-h1-unclear.pdf': make_pdf(UNCLEAR),
        'synthetic-invoice.pdf': make_pdf(NOT_A_STATEMENT),
        'synthetic-scan.pdf': make_scan(),
        'synthetic-password-protected.pdf': make_pdf(CLEAN, password=PASSWORD),
    }.items():
        (SAMPLES / name).write_bytes(content)
