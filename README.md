# InstaGrow Cloud

A small cloud-deployable Instagram growth workspace. It tracks follower snapshots, estimates changes, and creates starter Reel concepts. It does **not** automate fake follows, create fake accounts, scrape users, or manipulate likes/comments.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app:app --reload
```

Open http://localhost:8000

## Run with Docker

```bash
docker compose up --build -d
```

Open http://localhost:8000. SQLite data is stored in a persistent Docker volume.

## Deploy to Render

1. Create a Git repository and push this project.
2. In Render, create a new Blueprint and select the repository.
3. Render reads `render.yaml`, builds the Docker image, and mounts persistent storage at `/data`.
4. Open the generated service URL.

For another cloud provider, deploy the Dockerfile and mount persistent storage at `/data`. Do not use ephemeral container storage for production data.

## What is included

- Responsive web dashboard
- Follower snapshots, profile visits, reach
- Change since previous snapshot
- Basic follow-conversion estimate
- Starter Reel hook and concept generator
- Health endpoint at `/api/health`
- Placeholder status endpoint for a future official Instagram API connection

## Instagram integration

The current app intentionally does not request Instagram passwords or perform automated follow/unfollow actions. To connect an account, create a Meta developer app, configure the relevant Instagram professional-account product and permissions, complete any required app review, and implement the approved OAuth flow and Insights endpoints. Store access tokens only as server-side secrets. Follow current Meta documentation because permissions and API versions can change.

## Production hardening

Before public launch, add:
- User authentication and per-user data isolation
- PostgreSQL instead of SQLite for multi-user scale
- HTTPS, rate limiting, audit logs, backups
- Secret manager for API keys and tokens
- CSRF protection and secure session cookies
- Privacy policy, terms, and data deletion workflow
- Background job queue for scheduled reporting
- An LLM provider integration using a server-side API key

## API endpoints

- `GET /api/health`
- `GET /api/overview`
- `POST /api/snapshots`
- `POST /api/ideas`
- `GET /api/ideas`
- `GET /api/instagram/status`
