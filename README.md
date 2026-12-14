# GoTec.AI — Proactive Personal AI Assistant

React + FastAPI starter project for the GoTec.AI technical assignment.

## Features included
- Single-session React chat UI.
- FastAPI REST API and WebSocket notifications.
- SQLite + SQLAlchemy persistence.
- Gmail OAuth 2.0 connection flow.
- Gmail history polling worker for local development.
- Configurable MCP stdio client with live tool discovery.
- OpenAI structured email analysis and task extraction.
- Task status updates and duplicate-task protection.
- Draft preview record and explicit approval endpoint before sending.
- `.env.example`, `.gitignore`, and a backend test.

## Setup

### Backend (Python 3.11+)
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```
Configure `OPENAI_API_KEY`, Google OAuth credentials, and MCP server settings in `backend/.env`. Put your downloaded Google OAuth client JSON at the configured `GOOGLE_CLIENT_SECRETS_FILE` path if your setup requires it. Never commit credentials.

### Frontend (Node 20+)
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173. Backend API docs: http://localhost:8000/docs.

### Gmail and MCP
1. Enable Gmail API in a Google Cloud project and create OAuth web credentials.
2. Set redirect URI to `http://localhost:8000/auth/google/callback`.
3. Configure a Gmail MCP server compatible with stdio transport using `MCP_SERVER_COMMAND`, `MCP_SERVER_ARGS_JSON`, and `MCP_SERVER_ENV_JSON`.
4. Visit `/auth/google` to connect the test account.
5. Inspect `/api/email/mcp/tools` to see the real tools and their schemas exposed by your MCP server.

The MCP client discovers tools rather than assuming server-specific tool names. Tool argument schemas differ between Gmail MCP servers; adapt the email operation mapping to the server you select. The monitoring worker uses Gmail history for change detection and verifies that MCP is available before processing. For a strict MCP-only read workflow, map the selected server's actual read tool schema into `workers/email_monitor.py`.

## Demo
Connect test Gmail → keep chat open → send a deadline email → wait for history polling → see proactive task notification → ask a follow-up → create a draft → approve send → mark task complete/dismissed.

## Production caveats
- Gmail Pub/Sub push requires Google Cloud Pub/Sub and a public HTTPS endpoint. Local history polling is provided as a fallback.
- SQLite token storage is for a controlled demo; production requires encrypted token storage, user authentication, and per-user isolation.
- Protect approval endpoints with authentication before public deployment.
- Never send without an explicit user action. The send endpoint only accepts a stored draft ID and checks its awaiting-approval status.
- No credentials are included. External OAuth/MCP/OpenAI configuration is required for live integrations.
