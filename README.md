# GitHub Sentinel

A CLI application that receives GitHub organization webhook events and alerts on suspicious behavior in real time.

---

## Suspicious Behaviors Detected

| # | Behavior | Rule |
|---|----------|------|
| 1 | Push during off-hours | Any push between **14:00–16:00 UTC** |
| 2 | Suspicious team name | Team created with name starting with **"hacker"** (case-insensitive) |
| 3 | Rapid repo deletion | Repository created and deleted in under **10 minutes** |

---

## Requirements

- Python **3.10+** (3.11 recommended)
- [uv](https://github.com/astral-sh/uv) (recommended) or pip
- [ngrok](https://ngrok.com/) (to expose your local server to GitHub)

---

## Setup

### 1. Create and activate a virtual environment

```bash
uv venv --python 3.11
source .venv/Scripts/activate   # Windows (bash/git-bash)
# or
.venv\Scripts\Activate.ps1      # Windows (PowerShell)
```

### 2. Install dependencies

```bash
uv pip install -r requirements.txt
```

### 3. Start the server

```bash
python main.py
```

The server listens on `http://localhost:8000`. You should see:

```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 4. Expose your local server with ngrok

In a separate terminal:

```bash
ngrok http 8000
```

Copy the `https://...ngrok-free.app` forwarding URL — you will need it for the webhook.

---

## GitHub Webhook Setup

Alerts for **push** events can be configured at the repository level or organization level. Alerts for **team** and **repository** lifecycle events require an **organization-level** webhook.

### Organization webhook (team + repo events)

1. Go to your GitHub org → **Settings → Webhooks → Add webhook**
2. Set **Payload URL** to `https://<your-ngrok-url>/webhook`
3. Set **Content type** to `application/json`
4. Under **Which events?** select **Let me select individual events** and check:
   - Pushes
   - Teams
   - Repositories
5. Make sure **Active** is checked, then click **Add webhook**

### Repository webhook (push events only)

Follow the same steps under a specific repo's **Settings → Webhooks** and select only **Pushes**.

> **Tip:** After saving, GitHub shows a delivery log under **Recent Deliveries**. You can use the **Redeliver** button to replay any past event without taking a real action.

---

## Running the Tests

```bash
pytest tests/
```

This runs:
- **Unit tests** — each detector tested in isolation (`tests/unit/`)
- **Integration tests** — full HTTP pipeline via FastAPI `TestClient` (`tests/integration/`)

---

## Design Decisions

### Plugin architecture — detectors and notifiers are independent

`BaseDetector` and `BaseNotifier` are abstract classes. Each detector implements a single `detect(event) -> Alert | None` method; each notifier implements `notify(alert)`. Neither knows about the other.

The `DetectorEngine` is the only place that connects them: it runs every event through every detector and forwards any resulting alert to every notifier. Adding a new detector or notifier means creating one new file and registering it in `main.py` — nothing else changes.

### Typed event model instead of raw dicts

Each GitHub event type is a `@dataclass` (`PushEvent`, `TeamCreatedEvent`, etc.). The webhook handler converts raw JSON into the appropriate typed object before it ever reaches a detector. Detectors work with typed fields (`event.pushed_at`, `event.team_name`), not dict key lookups, which eliminates a whole class of runtime errors and makes the code self-documenting.

### Detectors ignore event types they don't own

Every detector starts with an `isinstance` guard and returns `None` for events it does not handle. This means the engine can broadcast every event to every detector safely — no routing table needed, and adding a new event type cannot break existing detectors.

### Stateful detection is isolated inside the detector

`RepoLifecycleDetector` keeps an in-memory dict of creation timestamps. This state lives entirely within the detector; the engine and notifiers are stateless. The class docstring notes that in a distributed deployment this dict would be replaced with Redis or a database — the interface stays the same.

