# Hustler Shield

Hustler Shield helps Kenyan borrowers check a digital loan app **before**
installing it or borrowing. It shows what a loan really costs, which risky
phone permissions an app asks for, and whether the lender appears in the
Central Bank of Kenya (CBK) digital credit provider directory, then explains
the combined result in plain English or Kiswahili.

- **Live app:** https://hustler-shield.vercel.app
- **API:** https://hustler-shield.onrender.com (interactive docs at `/docs`)
- **Hackathon:** GenHacks 2026, track: AI, Agentic Systems, Cybersecurity, and Dev Tools

The app is mobile-first, works on low-end Android phones, and can be installed
to the home screen as a progressive web app (PWA).

## Problem

Loan offers can be difficult to compare when fees are deducted before
disbursement or when the full repayment cost is unclear. Some loan apps also
request access to contacts, SMS, or call logs, and borrowers may not know
whether a lender appears on an official list.

**Illustrative persona (fictional):** Amina is a mama mboga in Kisumu
considering a KES 40,000 offer with KES 4,000 deducted upfront and KES 4,000
due in fees after 30 days. She receives KES 36,000 but repays KES 44,000, a
simple annualised cost of 270.4%. See [docs/personas.md](docs/personas.md) for
all four fictional examples.

User scenarios are fictional, based on publicly reported patterns in Kenya's
digital lending market. They are not interviews or claims about a specific
lender, and they contain no statistics.

## Features

| Tab | What it does | Endpoint |
| --- | --- | --- |
| **Cost** | Shows amount received, total repaid, total cost, cost over the term, simple annualised cost, and a colour-coded cost level. Includes a fictional example. | `POST /api/cost` |
| **Scan** | Reads the permissions declared in an uploaded APK with Androguard and gives a heuristic 0–100 permission-risk score with a plain explanation for each flagged permission. The APK is deleted straight after analysis. | `POST /api/scan` |
| **Check** | Fuzzy-matches a lender or app name against the CBK digital credit provider directory (updated September 29, 2026), then optionally asks Gemini for a plain-language verdict combining all three results, with official reporting channels. | `POST /api/licence-check`, `POST /api/explain` |
| **Report** | Lets a borrower privately report a loan app's behaviour by issue category. Phone numbers and emails in the details are removed before saving. Reports are not published. | `POST /api/report` |

Everything is available in English and Kiswahili.

## Architecture

```mermaid
flowchart LR
    U[Borrower's phone<br/>React + Vite PWA<br/>on Vercel] -->|HTTPS JSON / APK upload| A[FastAPI backend<br/>on Render]
    A --> C[Cost calculator]
    A --> S[APK scanner<br/>Androguard + permission scoring]
    A --> L[Licence check<br/>rapidfuzz + CBK directory JSON]
    A --> R[Reports<br/>JSON lines file]
    A -->|cost, permission and<br/>directory summaries only| G[Google Gemini API]
```

- The frontend never sees the Gemini key; only the backend calls Gemini.
- `/api/explain` re-runs the licence check on the server instead of trusting
  a licence status sent by the browser.
- Gemini receives the calculated summaries only, never the APK or any report.

## Tools used

- **Backend:** Python 3.13, FastAPI, Pydantic, Androguard, rapidfuzz,
  google-genai (Gemini), python-dotenv, pytest
- **Frontend:** React 19, Vite, oxlint; hand-written web app manifest and
  service worker
- **Data:** CBK *Directory of Digital Credit Providers* (September 2026),
  extracted with pypdf into `data/licensed_lenders.json`
- **Hosting:** Vercel (frontend), Render (backend)

## Screenshots

_Screenshots to be added: Cost result, Scan result, Check with explanation,
Report form, and the installed app on an Android home screen._

## Safety notes

- The scanner reads declared permissions only. It is a heuristic, not a
  malware scan, and does not inspect runtime behaviour or verify signatures.
  Uploads are limited to 50 MB and 30 per minute per backend process.
- A missing directory match means "Not found in the CBK digital credit
  provider directory," not that a provider is illegal. Fuzzy matches are
  suggestions, not proof of identity. The directory covers digital credit
  providers only; banks, SACCOs, and microfinance institutions are regulated
  separately.
- Explanations are limited to 10 per minute and reports to 10 per minute per
  backend process.

## Project structure

```text
backend/   FastAPI API, scanner, licence check, explainer, reports, tests
data/      CBK directory PDF and extracted JSON
docs/      Fictional personas
frontend/  React + Vite PWA
```

## Backend setup (PowerShell)

From the project directory:

```powershell
py -3.11 -m venv .venv
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
python -m uvicorn main:app --reload --app-dir backend --no-access-log
```

Add your Gemini API key to the local `.env` file as `GEMINI_API_KEY`. The key
is used only by the backend and must never be added to frontend code or
committed. The default model is configured by `GEMINI_MODEL` in `.env.example`.

In another PowerShell window, run the tests:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pytest backend -q
```

The API is available at `http://127.0.0.1:8000`; its interactive API
documentation is at `http://127.0.0.1:8000/docs`.

## Frontend setup (PowerShell)

Start the backend in one PowerShell window using the command above. In a
second window:

```powershell
Set-Location frontend
npm install
npm run dev
```

Vite serves the app at `http://localhost:5173` and proxies `/api` requests to
the local backend. For a deployed frontend, set `VITE_API_URL` to the
backend URL before building.

## Deployment

**Backend (Render web service)**

| Setting | Value |
| --- | --- |
| Root Directory | _(blank: the repository root)_ |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `python -m uvicorn main:app --app-dir backend --host 0.0.0.0 --port $PORT --no-access-log` |
| Health Check Path | `/health` |

The Python version comes from `.python-version`. Set these environment
variables: `GEMINI_API_KEY`, `GEMINI_MODEL`, and `CORS_ORIGINS` (exact
frontend origins, comma-separated, no trailing slash). If `CORS_ORIGINS` is
unset, `https://hustler-shield.vercel.app` and the local Vite origins are
allowed. Vercel preview URLs must be added explicitly.

If Root Directory is set to `backend`, use
`python -m uvicorn main:app --host 0.0.0.0 --port $PORT --no-access-log`
instead; `backend/requirements.txt` points to the root requirements file.

**Frontend (Vercel)**

Set Root Directory to `frontend` and set `VITE_API_URL` to the backend URL
(for example `https://hustler-shield.onrender.com`). Vite inlines the value at
build time, so redeploy after changing it. To test the PWA locally, run
`npm run build` then `npm run preview`; the service worker is not registered
by `npm run dev`.

**Hosting notes:** Render's free tier sleeps when idle, so the first request
can take up to a minute. Its filesystem is ephemeral, so reports saved to
`REPORTS_PATH` are lost on redeploy unless it points at a persistent disk.

## Privacy

APK uploads are read in 1 MiB chunks into a temporary disk file while the
manifest is analyzed, then deleted on success or error. The endpoint does not
load the entire APK into memory, and files are not stored by the app. No account
or personal details are requested or stored; the scanner rate limit uses
aggregate request timestamps rather than retaining client addresses. The
development Uvicorn command disables access logs. A hosting provider may
still process IP addresses or request metadata in its own technical logs, so
check its retention and privacy settings before deploying. The upload limit
is shared across all requests handled by each backend process; separate worker
processes maintain separate limits. The scanner reports permissions declared
in the manifest; its permission scoring is heuristic only, not a malware scan.
It does not inspect runtime behavior or verify an APK signature. When requested, Gemini receives the calculated loan summary, permission
summary, and locally checked directory result—not the APK itself. AI text can
still be wrong; use it as a
plain-language aid and check important facts against the displayed results.

To create a safe test APK, create a tiny Android app you control in Android
Studio, add a test permission such as
`<uses-permission android:name="android.permission.READ_CONTACTS" />` inside
its manifest, then select **Build > Build Bundle(s) / APK(s) > Build APK(s)**.
Upload the resulting debug APK (usually
`app\build\outputs\apk\debug\app-debug.apk`) to the local scanner; do not
install it or upload a real lender APK containing private data. Alternatively,
use an open-source sample APK only after checking its source and license.
To regenerate the two ignored manifest-only scanner fixtures, run
`.\.venv\Scripts\python.exe backend\tools\make_test_apk.py` from the repository
root; this requires an Android SDK with `aapt` and a platform `android.jar`.
Loan cost calculations are estimates based only on the entered amounts and
use simple annualisation; they do not include unentered charges, late fees,
rollover fees, instalments, or compounding.

## Limitations

- Cost estimates use only the entered amounts and simple annualisation; late
  fees, rollover fees, instalments, and compounding are not modelled.
- The permission score is heuristic and reads the manifest only.
- The lender directory is a local snapshot and must be refreshed manually when
  CBK publishes a new list.
- AI explanations can be wrong; the app shows the underlying results next to
  them.
- Reports are stored in a local file and lost on Render redeploys.
- Rate limits are per backend process and kept in memory.

## Future work

- Persistent report storage (for example Supabase or a managed database) with
  a review workflow.
- Instalment and rollover modelling in the cost calculator.
- Look up apps by name or Play Store link instead of requiring an APK.
- Automatic checks for a newer CBK directory.
- Usability testing with real borrowers and Kiswahili review by native
  speakers.

## Fictional examples

All people and quotes in [docs/personas.md](docs/personas.md) are explicitly
labeled **Illustrative persona (fictional)**. They are for demo and usability
testing only and do not represent real borrowers or interviews.

## Licence

[MIT](LICENSE)
