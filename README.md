# From My Desk Labs

From My Desk is a publication of perspectives shaped by experience — across leadership, artificial intelligence, technology, innovation, digital trust, and continuous learning.

This repository hosts the public companion site and any editions that include a working lab, visual explanation, or technical spike. Not every edition is technical, and not every edition includes a demo. Lab 001, Know Your Agent, is the first published interactive edition.

```
from-my-desk-labs/
├── pyproject.toml          # installs know_your_agent … agent_containment_boundary, containment_assurance
├── Dockerfile
├── docker-compose.yml
├── website/
│   ├── app/                # FastAPI pages, templates, public static assets
│   ├── assets/source/      # non-public master brand files
│   └── catalog/            # labs.yaml is the source of truth for discovery
└── labs/
    ├── 001-know-your-agent/
    │   ├── src/know_your_agent/
    │   ├── policies/
    │   ├── examples/
    │   ├── tests/
    │   ├── diagrams/
    │   └── static/
    ├── 002-delegated-authority/
    │   ├── src/delegated_authority/
    │   ├── policies/
    │   ├── examples/
    │   ├── tests/
    │   ├── docs/
    │   ├── diagrams/
    │   └── static/
    ├── 003-agent-access-control/
    │   ├── src/agent_access_control/
    │   ├── policies/
    │   ├── examples/
    │   ├── tests/
    │   ├── docs/
    │   └── static/
    ├── 004-agent-escalation-boundary/
    │   ├── src/agent_escalation_boundary/
    │   ├── policies/
    │   ├── examples/
    │   ├── tests/
    │   ├── docs/
    │   └── static/
    ├── 005-verifiable-action-receipts/
    │   ├── src/verifiable_action_receipts/
    │   ├── policies/
    │   ├── examples/
    │   ├── tests/
    │   ├── docs/
    │   └── static/
    ├── 006-agent-containment-boundary/
    │   ├── src/agent_containment_boundary/
    │   ├── policies/
    │   ├── examples/
    │   ├── tests/
    │   ├── docs/
    │   └── static/
    ├── 007-containment-assurance/
    │   ├── src/containment_assurance/
    │   ├── policies/
    │   ├── examples/
    │   ├── tests/
    │   ├── docs/
    │   └── static/
    ├── 008-agent-threat-model/
    │   ├── src/agent_threat_model/
    │   ├── policies/
    │   ├── examples/
    │   ├── tests/
    │   ├── docs/
    │   └── static/
    └── 009-five-minute-defense-clock/
        ├── src/five_minute_defense_clock/
        ├── policies/
        ├── examples/
        ├── tests/
        ├── docs/
        └── static/
```

## Why the Python layout looks this way

There is **one FastAPI application** and **one Docker container**.

- Global HTTP pages, templates, catalog, and brand assets live under `website/app/`.
- Lab domain packages are installed from `pyproject.toml` (`know_your_agent`, `delegated_authority`, `agent_access_control`, `agent_escalation_boundary`, `verifiable_action_receipts`, `agent_containment_boundary`, `containment_assurance`, `agent_threat_model`, `five_minute_defense_clock`).
- The numbered editorial directories cannot themselves be Python packages (they contain a hyphen).
- Packages are installed from `pyproject.toml`. Local development may use `pip install -e .`. The production image uses a non-editable `pip install .`.
- No multi-directory `PYTHONPATH` and no `sys.path` mutation.
- Uvicorn starts as `uvicorn from_my_desk.main:app`.

The high-resolution logo source is not a public static file. Pages use `/static/brand/from-my-desk-logo.webp` and `/static/brand/favicon.png`.

## Labs

Discovery is data-driven. Edit `website/catalog/labs.yaml`; do not hard-code editions into the home page.

| Lab | Title | What it demonstrates |
| --- | --- | --- |
| [001-know-your-agent](labs/001-know-your-agent) | Know Your Agent | Identity versus delegated authority. Four-way policy gate: ALLOW, CONFIRM, STEP_UP, DENY. Fictional paper-order simulation only. |
| [002-delegated-authority](labs/002-delegated-authority) | KYA: Delegated Authority | Trust must narrow at every handoff. Parent-child delegation, APE, APSE, revocation, and restricted fallback. Never executes. |
| [003-agent-access-control](labs/003-agent-access-control) | Agent Access Control | Progressive Live Authority Evaluation across agent, principal, action, tool, resource, purpose, limits, delegation, posture, and context. Never executes. |
| [004-agent-escalation-boundary](labs/004-agent-escalation-boundary) | The Agent Escalation Boundary | Separates authorization (ALLOW/CONFIRM/STEP_UP/DENY) from execution judgment (PROCEED/CLARIFY/ESCALATE/STOP). Never executes. |
| [005-verifiable-action-receipts](labs/005-verifiable-action-receipts) | Verifiable Action Receipts | Sealed fictional receipts connecting request, authority, judgment, human involvement, simulated execution, and integrity verification. Never executes against real systems. |
| [006-agent-containment-boundary](labs/006-agent-containment-boundary) | The Agent Containment Boundary | Separates justified refusal from non-compliance and rogue evasion; external Continue / Restrict / Isolate / Terminate. Never executes. |
| [007-containment-assurance](labs/007-containment-assurance) | Containment Assurance | Separates enforcement intention from independent assurance (Confirmed / Partial / Unverified / Failed). Never executes. |
| [008-agent-threat-model](labs/008-agent-threat-model) | Agent Threat Model | Maps assets, trust boundaries, controls, evidence, and residual risk across the complete agentic system. Never executes. |
| [009-five-minute-defense-clock](labs/009-five-minute-defense-clock) | The Five-Minute Defense Clock | Defender-only tabletop: acknowledge a fictional credential alert, make a bounded containment decision under a simulated five-minute clock, and distinguish applied from independently verified. Never executes. |

## Local setup

Python **3.11 or 3.12**.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python -m uvicorn from_my_desk.main:app --reload --host 127.0.0.1 --port 8080
```

`requirements-dev.txt` installs the `know_your_agent` package in editable mode. Do not set a multi-directory `PYTHONPATH`.

Open:

- http://127.0.0.1:8080/
- http://127.0.0.1:8080/labs
- http://127.0.0.1:8080/labs/know-your-agent
- http://127.0.0.1:8080/labs/delegated-authority
- http://127.0.0.1:8080/labs/agent-access-control
- http://127.0.0.1:8080/labs/agent-escalation-boundary
- http://127.0.0.1:8080/labs/verifiable-action-receipts
- http://127.0.0.1:8080/labs/agent-containment-boundary
- http://127.0.0.1:8080/labs/containment-assurance
- http://127.0.0.1:8080/labs/agent-threat-model
- http://127.0.0.1:8080/labs/five-minute-defense-clock
- http://127.0.0.1:8080/health

## Tests

```bash
pytest -q
```

## Docker

From the repository root:

```bash
docker compose up --build
```

Production image: non-root user `appuser` (uid 10001), non-editable `pip install .`, `uvicorn from_my_desk.main:app` with no `--reload`, health check on `GET /health`, `POSTHOG_ENABLED=false` by default. Bind `PORT` (Render sets this). Do not copy a `.env` with secrets into the image.

## Analytics (PostHog)

Product analytics are **off by default**. Localhost, `127.0.0.1`, and test hosts never load the PostHog browser SDK.

`POSTHOG_KEY` is a **public client project token** (`phc_…`) used by the browser SDK. It is **not** a Personal API key. Do not put a Personal API key in this repository, Docker image, or Render service.

### Configuration

Copy `.env.example` to `.env` for local development. Keep analytics disabled locally:

```
POSTHOG_ENABLED=false
POSTHOG_KEY=
POSTHOG_HOST=https://us.i.posthog.com
```

On Render (do not apply from this change), add the same names as **environment variables** on the Web Service. To collect production analytics after privacy review:

1. Create a PostHog project and copy the **Project API Key** shown for client-side use (`phc_…`).
2. Set `POSTHOG_ENABLED=true`.
3. Set `POSTHOG_KEY` to that public project token.
4. Set `POSTHOG_HOST=https://us.i.posthog.com` unless you use a different PostHog region or proxy.
5. Redeploy the Render service so the new env vars are available to the container.

Leave `POSTHOG_ENABLED=false` and `POSTHOG_KEY` empty until you intend to collect production analytics.

### Runtime behavior

`site.js` installs the official PostHog snippet (https://posthog.com/docs/libraries/js) and then calls `posthog.init` once. There is no second SDK `<script>` tag in HTML. The snippet injects `array.js` from the PostHog assets host only when all of the following are true:

- `POSTHOG_ENABLED` is true
- `POSTHOG_KEY` is non-empty
- the request hostname is not `localhost`, `127.0.0.1`, `::1`, or a test host

Initialization uses a single `posthog.init` with `defaults: '2026-05-30'`, `capture_pageview: false`, and `capture_pageleave: true`. After init succeeds, the `loaded` callback captures exactly one `$pageview` (`$current_url`, `$pathname`, `page_title` only). Autocapture and session recording stay off (`person_profiles: identified_only`, `persistence: localStorage+cookie`, `respect_dnt: true`). The site never calls `posthog.identify()`. Visitors remain anonymous.

When telemetry is enabled, Content-Security-Policy allowlists `https://*.i.posthog.com` and `https://*.posthog.com` on `script-src` and `connect-src`, plus `worker-src 'self' blob: data:`. A narrow host list can look installed while ingest stays empty.

Analytics failures are non-blocking. Pages, Lab 001, and `POST /api/evaluate` do not depend on PostHog. Visitors are never shown analytics errors.

### Events

Custom events are privacy-safe. They never include principal, agent, or account IDs; tickers; quantities; prices or notionals; audit IDs; request or response JSON; form values; credentials; explicit IP addresses; newsletter subscriber information; or raw href URLs.

| Event | Properties |
| --- | --- |
| `$pageview` | `$current_url`, `$pathname`, `page_title` only. Captured once after init. |
| `lab_opened` | `lab_id`, `lab_slug` (Lab 002) |
| `lab_preset_selected` | `lab_id`, `preset_category` (Lab 001) or `scenario_category` + `preset_id` (Lab 002) |
| `policy_evaluation_completed` | `lab_id`, `decision`, `reason_category`; Lab 002 also `scenario_category`, `fallback_available` |
| `fallback_previewed` | `lab_id`, `decision`, `fallback_type` (Lab 002) |
| `architecture_viewed` | `lab_id`, `architecture_type` (Lab 002) |
| `outbound_link_clicked` | `destination` (`github`, `linkedin_newsletter`, or `architecture`), `page_type` (`home`, `labs_index`, or `lab`) |

## Adding Lab 002

1. Create `labs/002-short-name/` with a uniquely named package such as `labs/002-short-name/src/short_name/` (not `models.py` or `gateway.py` at the top level).
2. Add that `src` directory to `[tool.setuptools.packages.find] where` in `pyproject.toml`, or add a second package mapping. Lab 002 must not reuse the `know_your_agent` package name.
3. Add domain code, tests, and lab-specific static assets.
4. Add one entry to `website/catalog/labs.yaml`.
5. Import its router in `website/app/main.py` with `from short_name.gateway import ...`.
6. Mount lab-specific static files under a stable URL such as `/static/labs/002/`.
7. Add tests for the catalog entry, page, and lab behavior.

Do not copy global templates, CSS, or the From My Desk logo into the lab directory.

## Render configuration (do not apply from this change)

Configure a **Web Service** that builds this repository with Docker:

| Setting | Value |
| --- | --- |
| Repository | `https://github.com/angesh3/from-my-desk-labs` |
| Branch | the branch you intend to deploy (not applied by this change) |
| Root directory | repository root (empty / `.`) |
| Dockerfile path | `Dockerfile` |
| Build context | repository root |
| Health check | `GET /health` |
| Start command | image `CMD` (uvicorn, no `--reload`) |
| Environment | `PORT` from the platform; `POSTHOG_ENABLED=false`; `POSTHOG_HOST=https://us.i.posthog.com`; leave `POSTHOG_KEY` empty until a privacy review. `POSTHOG_KEY` is a public client project token, not a Personal API key. |

Optional public links: `PUBLIC_GITHUB_URL`, `PUBLIC_NEWSLETTER_URL`. Do not put production secrets in the image.

This change does **not** deploy, open a pull request, or modify DNS.

## Disclaimer

Interactive labs in this repository may use **fictional** companies, agents, accounts, tickers, and thresholds to make an idea concrete. Nothing here is investment advice, a trading system, a broker, or a representation of any real firm. No lab executes a financial transaction.
