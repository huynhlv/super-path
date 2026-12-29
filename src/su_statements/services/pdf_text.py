"""Read the text of a PDF in a separate, time-limited process.

A malformed or hostile PDF can hang or exhaust the parser, which must not take
the worker down with it. This module is also the program that child runs, so it
must not import Django. Neither may the `__init__.py` files above it.
"""
import io
import json
import subprocess
import sys
from pathlib import Path

SOURCE_ROOT = Path(__file__).resolve().parents[2]
MAX_TEXT_CHARS = 500_000


class PdfTextError(Exception):
    """`code` is a StatementImport.FailureCode value."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def read_pdf_text(content: bytes, *, max_pages: int, timeout: float) -> str:
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'su_statements.services.pdf_text', str(max_pages)],
            input=content,
            capture_output=True,
            cwd=SOURCE_ROOT,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise PdfTextError('timeout') from exc
    if result.returncode != 0:
        raise PdfTextError('unreadable')
    output: dict[str, str] = json.loads(result.stdout)
    if 'error' in output:
        raise PdfTextError(output['error'])
    return output['text']


def _extract(content: bytes, max_pages: int) -> dict[str, str]:
    import pdfplumber
    from pdfminer.pdfdocument import PDFPasswordIncorrect
    from pdfplumber.utils.exceptions import PdfminerException

    try:
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            if len(pdf.pages) > max_pages:
                return {'error': 'too_many_pages'}
            text = '\n'.join(page.extract_text() or '' for page in pdf.pages)
    except (PdfminerException, PDFPasswordIncorrect) as exc:
        causes = (exc, *exc.args)
        encrypted = any(isinstance(cause, PDFPasswordIncorrect) for cause in causes)
        return {'error': 'encrypted' if encrypted else 'unreadable'}
    # PostgreSQL cannot store NUL characters.
    text = text.replace('\x00', '')
    if not text.strip():
        return {'error': 'no_text'}
    if len(text) > MAX_TEXT_CHARS:
        return {'error': 'too_many_pages'}
    return {'text': text}


if __name__ == '__main__':
    json.dump(_extract(sys.stdin.buffer.read(), int(sys.argv[1])), sys.stdout)
