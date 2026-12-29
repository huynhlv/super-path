# Sample PDFs

All of them are generated and contain synthetic data only. Recreate them with:

```bash
uv run python src/su_statements/tests/pdfs.py
```

| File | What happens when `sarah-synthetic` uploads it |
|---|---|
| `synthetic-statement-2025-h2.pdf` | Read without issues, ready to confirm |
| `synthetic-statement-2026-h1-unclear.pdf` | Needs corrections: no insurance total, two closing balances, an unclear category, an unreadable line. Upload it after confirming the first one |
| `synthetic-invoice.pdf` | Fails: not a superannuation statement |
| `synthetic-scan.pdf` | Fails: only a picture, no readable text |
| `synthetic-password-protected.pdf` | Fails: password protected (the password is `synthetic`) |

`test_sample_files_behave_as_documented` checks these outcomes.
