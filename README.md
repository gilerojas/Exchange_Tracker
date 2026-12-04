# Exchange Tracker

Every morning at 6:37 (Santo Domingo time), a GitHub Actions job reads the day's USD to DOP buy and sell rates from Banco Popular's website, posts them to a WhatsApp group and adds a row to a Google Sheet. It has run daily since July 2025, so the team starts the day with the rate in hand and the sheet keeps the full history.

## How it works
| Step | File | What it does |
|---|---|---|
| Read | `src/scraper.py` | Opens the bank's page in headless Chrome (Selenium) and reads the buy and sell rates |
| Send | `src/messenger.py` | Posts the rates to a WhatsApp group through WaSenderAPI |
| Log | `src/sheets_logger.py` | Appends date, buy and sell to a Google Sheet (gspread, service account) |
| Run | `main.py`, `.github/workflows/daily_exchange_push.yml` | Runs the three steps on a daily schedule, or by hand from the Actions tab |

## Run it
1. Install: `pip install -r requirements.txt` (Chrome must be installed for Selenium).
2. Set these variables in a local `.env`, or as repository secrets for Actions:

| Variable | What it is |
|---|---|
| `WASENDER_API_KEY` | WaSenderAPI key |
| `GRUPO_FINANZAS_ID` | WhatsApp group or number that receives the message |
| `GOOGLE_SHEET_ID` | ID of the sheet that keeps the history |
| `GOOGLE_CREDENTIALS_JSON` | Path to the Google service-account JSON (in Actions, decoded from the `GOOGLE_CREDENTIALS_B64` secret) |

3. Run: `python main.py`

No keys or IDs live in the code; everything comes from the environment.

## Limits
- It depends on the bank's page layout. When the page changed in February 2026, the job failed until the scraper was updated; what happened and how it was fixed is in [`docs/incidents/2026-02-11_modal_ids_migration.md`](docs/incidents/2026-02-11_modal_ids_migration.md).
- One source (one bank), one currency pair.
