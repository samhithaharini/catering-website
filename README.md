# Sri Amuthan Catering

Full-stack catering website and quote enquiry system for **Sri Amuthan Catering** (Unjavelampatti, Pollachi).


The application pairs a responsive **React + Vite + Bootstrap 5** frontend with a **FastAPI** backend backed by **SQLite** (local development) or **PostgreSQL** (production), including an outbox-backed SMTP email notification pipeline.

---

## Features

- **Landing & Showcase Pages:** Event services (weddings, corporate events, private parties, cocktail receptions, buffets, plated dinners), filterable dish cards (`V` / `NV`), event gallery with keyboard-accessible lightbox, and dietary overview.
- **Daily Menu (`/menus`):** Daily rice dishes, snacks, and full vegetarian / non-vegetarian meal booking information.
- **Quote Request Workflow (`/quote`):** Client- and server-validated enquiry form with honeypot spam filtering, request-size caps, and IP rate limiting.
- **AI Customer Query Chatbot:** Floating assistant widget across all pages backed by `/api/chat`, supporting `GEMINI_API_KEY` or `OPENAI_API_KEY` with an automatic grounded catering fallback.
- **Reliable Notifications:** Enquiries are persisted before queuing email alerts in `notification_outbox` with exponential-backoff retries.

---

## Tech Stack

| Layer | Technology |
| --- | --- |
| Frontend | React 19, Vite 8, Bootstrap 5, `oxlint` |
| Backend | Python 3, FastAPI, Pydantic v2, Uvicorn |
| Database | SQLite (default local) / PostgreSQL (`psycopg`) |
| Deployment | Docker Compose + Caddy, or Vercel (frontend + API) |

---

## Project Structure

```text
.
├── backend/
│   ├── feast_api/
│   │   ├── config.py          # Environment-backed configuration
│   │   ├── database.py        # SQLite/PostgreSQL connections, migrations, backups
│   │   ├── main.py            # FastAPI app factory & lifespan worker
│   │   ├── middleware.py      # Rate limiting, request size limits, request logging
│   │   ├── router.py          # API endpoints (/api/quotes, /api/cron/notifications)
│   │   ├── schemas.py         # Pydantic request validation
│   │   └── services.py        # Quote persistence & SMTP notification delivery
│   ├── migrate_sqlite_to_postgres.py
│   ├── requirements.txt
│   └── server.py              # Local server & database maintenance CLI
├── frontend/
│   ├── public/img/            # Public section backgrounds
│   ├── src/
│   │   ├── assets/            # Dish photography
│   │   ├── components/        # Navbar, Footer, QuoteForm, DishesSection, etc.
│   │   ├── pages/             # HomePage, MenusPage
│   │   └── App.jsx
│   ├── Caddyfile
│   ├── package.json
│   ├── vercel.json
│   └── vite.config.js
└── compose.yaml               # Production Docker Compose stack (Caddy + FastAPI)
```

---

## Local Development

### Prerequisites

- **Node.js** (18+ recommended) and `npm`
- **Python 3** (`py` launcher on Windows or `python3`)

### 1. Start the Backend API

From the repository root:

```powershell
cd backend
py -m pip install -r requirements.txt
py server.py
```

The API listens on `http://127.0.0.1:8000` by default and stores local enquiries in `backend/data/quotes.db`.

### 2. Start the Frontend

In a second terminal from the repository root:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL printed in the terminal (typically `http://localhost:5173`). During development, Vite proxies `/api` and `/health` requests to `http://127.0.0.1:8000`.

### Frontend Scripts

Run inside `frontend/`:

| Command | Purpose |
| --- | --- |
| `npm run dev` | Start the Vite development server |
| `npm run build` | Build production assets into `frontend/dist` |
| `npm run lint` | Run `oxlint` static checks |
| `npm run preview` | Preview the production build locally |

---

## API Endpoints

| Method & Path | Description |
| --- | --- |
| `POST /api/quotes` | Validate and store a new catering quote request (`201 Created`) |
| `POST /api/chat` | Customer-query AI assistant endpoint (LLM when configured, grounded fallback otherwise) |
| `GET /health` | Health check returning `{"status": "ok"}` |
| `GET /api/cron/notifications` | Process pending email notifications (requires `Authorization: Bearer <CRON_SECRET>`) |

---

## Environment Variables

For local runs, create a `.env` file in the repository root (shell environment variables take precedence).

| Variable | Description | Default |
| --- | --- | --- |
| `DATABASE_URL` | PostgreSQL connection string (pooled in production) | `""` (uses SQLite) |
| `DATABASE_URL_UNPOOLED` | Direct PostgreSQL URL used for schema migrations | `""` |
| `FEAST_DB_PATH` | SQLite database file path | `backend/data/quotes.db` |
| `FEAST_HOST` | API bind host | `127.0.0.1` |
| `FEAST_PORT` | API bind port (overridden by `PORT` if set) | `8000` |
| `FEAST_CORS_ORIGINS` | Comma-separated allowed frontend origins | `""` |
| `FEAST_RATE_LIMIT` | Max requests per IP per window | `10` |
| `FEAST_RATE_WINDOW_SECONDS` | Rate-limit window duration in seconds | `60` |
| `FEAST_CHAT_RATE_LIMIT` | Max chat requests per IP per window | `20` |
| `GEMINI_API_KEY` | Optional Google Gemini API key for `/api/chat` | `""` |
| `GEMINI_MODEL` | Gemini model ID used when `GEMINI_API_KEY` is set | `gemini-2.5-flash` |
| `OPENAI_API_KEY` | Optional OpenAI API key for `/api/chat` (used if Gemini is unset) | `""` |
| `OPENAI_MODEL` | OpenAI model ID used when `OPENAI_API_KEY` is set | `gpt-4o-mini` |
| `FEAST_SMTP_HOST` | SMTP server hostname (enables email alerts when set) | `""` |
| `FEAST_SMTP_PORT` | SMTP port | `587` |
| `FEAST_SMTP_USER` | SMTP username | `""` |
| `FEAST_SMTP_PASSWORD` | SMTP password or app password (e.g. Google App Password) | `""` |
| `FEAST_SMTP_STARTTLS` | Enable STARTTLS (`true` / `false`) | `true` |
| `FEAST_SMTP_SSL` | Enable implicit SSL (`true` / `false`) | `false` |
| `FEAST_NOTIFICATION_FROM` | Sender address for enquiry emails | `""` |
| `FEAST_NOTIFICATION_TO` | Recipient inbox for enquiry alerts | `""` |
| `CRON_SECRET` | Bearer token protecting `/api/cron/notifications` | `""` |
| `VITE_API_BASE_URL` | Frontend build-time API origin for split deployments | `""` (same origin) |

> If SMTP variables are omitted, quote enquiries are still saved to the database without sending email notifications.

---

## Database Maintenance

Run from `backend/`:

- **Back up local SQLite database:**
  ```powershell
  py server.py --backup
  ```
- **Back up and purge enquiries older than N days:**
  ```powershell
  py server.py --purge-older-than-days 90
  ```
- **Migrate local SQLite enquiries to PostgreSQL** (with `DATABASE_URL` set):
  ```powershell
  py migrate_sqlite_to_postgres.py
  ```

---

## Deployment

### Vercel (Separate Frontend & API Projects)

1. Import the repository as the **API project** with Root Directory set to `backend`. Configure `DATABASE_URL`, `DATABASE_URL_UNPOOLED`, `CRON_SECRET`, and SMTP variables if needed.
2. Import the repository as the **Frontend project** with Root Directory set to `frontend` and set `VITE_API_BASE_URL` to the deployed API URL.
3. Set `FEAST_CORS_ORIGINS` on the API project to the exact frontend URL (including `https://`) and redeploy the API.
4. Verify `/health` on the API. Test `/quote` on an isolated preview database with SMTP mocked or disabled.
5. The API project's `backend/vercel.json` schedules a daily outbox retry at 02:00 UTC. Set `CRON_SECRET` on the API project so Vercel can authorize the retry request.

### Docker Compose

1. Set `DOMAIN` (pointing to your server's DNS) and any desired SMTP/`DATABASE_URL` variables in `.env`.
2. Build and start the stack from the repository root:
   ```bash
   docker compose up --build -d
   ```
   Caddy serves the built frontend on ports `80`/`443` with automatic TLS and proxies API traffic to the internal FastAPI container. When `DATABASE_URL` is blank, SQLite data persists in the `feast-data` Docker volume.
