# Nova

Nova is an AgentiveX research assistant. This first MVP is a local, source-grounded evidence brief builder: users provide a research question and source excerpts, and Nova returns exact, citation-linked sentences selected by simple query-term overlap.

See [docs/HANDOFF.md](docs/HANDOFF.md) for the current plan and status, including claim checking (`POST /api/v1/claim-checks`).

## MVP boundary

- Sources and excerpts are entered by the user; Nova does not crawl URLs or call a search provider.
- No LLM is connected. Nova does not synthesize conclusions, assign confidence, or verify source claims.
- Data stays in browser memory and the local API process; there is no login, database, or persistence.
- Use synthetic/public material only. This local MVP is not production-ready and must not receive confidential or personal data.

## Repository structure

```text
apps/web/                 React + TypeScript + Vite UI
services/api/             FastAPI source-grounded evidence API
services/api/tests/       API validation and behavior tests
docs/                     Product, architecture, security, and operations docs
.github/workflows/ci.yml  API tests and web typecheck/build
```

## Local development

Requirements: Node.js 22+ and Python 3.11+.

Create a Python virtual environment and install the pinned API/test dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r services\api\requirements.txt
```

Start the API in one terminal:

```powershell
.\.venv\Scripts\python.exe -m uvicorn services.api.app.main:app --reload --host 127.0.0.1 --port 8000
```

Install and start the web app in another terminal:

```powershell
npm ci --prefix apps\web
npm run dev --prefix apps\web
```

Open the local Vite URL printed in the terminal. The API listens only on loopback.

## Checks

```powershell
.\.venv\Scripts\python.exe -m pytest services\api\tests
npm ci --prefix apps\web
npm run build --prefix apps\web
```

## Documentation

- [Product overview](docs/product/overview.md)
- [Architecture](docs/architecture/overview.md)
- [Security baseline](docs/security/baseline.md)
- [Operations readiness](docs/operations/readiness.md)
- [Contributing](CONTRIBUTING.md)
- [Security reporting](SECURITY.md)
