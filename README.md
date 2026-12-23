# Hustler Shield

Hustler Shield is a mobile-first project to help Kenyan borrowers review a
digital loan offer before installing an app or borrowing. It is an MVP with a
loan cost calculator, an APK permission review, a lender directory check,
AI plain-language explanations, and private app reporting. It can be installed
to a phone's home screen as a progressive web app (PWA).

## Problem

Loan offers can be difficult to compare when fees are deducted before
disbursement or when the full repayment cost is unclear. The project aims to
make the cash received, total repayment, and cost easier to understand, and
to help people inspect app permissions and check lender names against an
officially sourced list.

**Illustrative persona (fictional):** Amina is a market trader considering a
KES 40,000 offer with KES 4,000 deducted upfront. This illustrative example
shows why borrowers may want to compare the amount received with the amount
due. See [docs/personas.md](docs/personas.md) for all four fictional examples.

These scenarios are fictional and are not interviews or claims about a
specific lender. They contain no statistics.

## Current status

- Implemented: cost calculation API (`POST /api/cost`), health check
  (`GET /health`), licensed-directory status metadata
  (`GET /api/licensed-lenders/status`), and a mobile-first React + Vite shell
  with an English/Swahili cost calculator, APK scanner (`POST /api/scan`),
  and lender directory check (`POST /api/licence-check`).
- Gemini-powered explanations are available through `POST /api/explain`.
  The backend rechecks the supplied lender name against the local directory
  rather than trusting a client-supplied licence status. Explanations have a
  shared limit of 10 requests per minute per backend process.
- App reports (`POST /api/report`): the Report tab lets a borrower describe a
  loan app's behaviour by choosing issue categories, with optional package,
  lender name, and details. Reports are stored as JSON lines at
  `REPORTS_PATH` (default `data/reports.jsonl`, gitignored) for later review;
  they are not published or shown to other users. Phone numbers and email
  addresses in the details are redacted server-side, only the submission date
  (not time) is kept, and reports share a limit of 10 per minute per backend
  process.
- PWA: the frontend ships a web app manifest, icons, and a service worker
  (production builds only) that caches the app shell for offline opening. API
  responses are never cached.
- The scanner reads the APK manifest with Androguard and assigns a
  heuristic permission-risk score only; it is not a malware scan or a
  guarantee that an app is safe.
  Uploads are limited to 50 MB, with a shared rate limit of 30 per minute
  across each backend process.
- The local provider data was extracted from the supplied directory PDF,
  updated September 29, 2026. It covers digital credit providers only. A
  missing match means “Not found in the CBK digital credit provider
  directory,” not that a provider is illegal. Fuzzy matches are suggestions,
  not proof of identity. Verify the source is current before relying on it.

## Project structure

```text
backend/   FastAPI API and tests
data/      Local reference data (to be sourced and verified)
docs/      Project documentation and fictional personas
frontend/  React + Vite mobile-first web app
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
the local backend. For a deployed frontend, set `VITE_API_BASE_URL` to the
backend URL before building.

## Deployment

- **Frontend (e.g. Vercel):** set `VITE_API_BASE_URL` to the backend URL and
  build with `npm run build` (output in `frontend/dist`). To test the PWA
  locally, run `npm run build` then `npm run preview`; the service worker is
  not registered by `npm run dev`.
- **Backend:** set `CORS_ORIGINS` to a comma-separated list of the exact
  frontend origins (for example `https://hustler-shield.vercel.app`). If it is
  unset, the Vercel production origin and the local Vite origins are allowed.
  Preview deployments use different URLs and must be added explicitly.
- Reports are written to a local file. On hosts with an ephemeral filesystem,
  point `REPORTS_PATH` at a persistent volume, or reports will be lost on
  restart.

## Privacy and limitations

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

## Fictional examples

All people and quotes in [docs/personas.md](docs/personas.md) are explicitly
labeled **Illustrative persona (fictional)**. They are for demo and usability
testing only and do not represent real borrowers or interviews.
