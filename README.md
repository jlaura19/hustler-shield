# Hustler Shield

Hustler Shield is a mobile-first project to help Kenyan borrowers review a
digital loan offer before installing an app or borrowing. It is an early MVP;
the existing implementation currently provides a loan cost API.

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
  with an English/Swahili cost calculator.
- Planned: PWA installability, APK permission scanner, lender-name matching,
  optional AI explanation, and app reporting. Scan, Check, and Report
  navigation currently leads to placeholders.
- The local provider data was extracted from the supplied directory PDF,
  updated September 29, 2026. It covers digital credit providers only. A
  missing match means “Not found in the CBK digital credit provider
  directory,” not that a provider is illegal. Verify the source is current
  before relying on the list.

## Project structure

```text
backend/   FastAPI API and tests
data/      Local reference data (to be sourced and verified)
docs/      Project documentation and fictional personas
frontend/  Planned React + Vite PWA
```

## Backend setup (PowerShell)

From the project directory:

```powershell
py -3.11 -m venv .venv
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --app-dir backend
```

In another PowerShell window, run the tests:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pytest backend\test_main.py -q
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

## Privacy and limitations

The scanner and report feature are not implemented yet, so their privacy
behavior is not yet verified. The intended scanner behavior is to analyze an
uploaded APK without retaining it. Do not upload sensitive files to this
prototype. Loan cost calculations are estimates based only on the entered
amounts and use simple annualisation; they do not include unentered charges,
late fees, rollover fees, or compounding.

## Fictional examples

All people and quotes in [docs/personas.md](docs/personas.md) are explicitly
labeled **Illustrative persona (fictional)**. They are for demo and usability
testing only and do not represent real borrowers or interviews.
