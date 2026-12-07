# Agent employee (Claude ↔ BottleCRM Tasks)

Production path for: **assign a Task to the AI user → worker runs Claude → results written back to CRM**.

## Flow

```
BottleCRM  task.created / task.updated (signed webhook)
    → POST /api/agent-bridge/webhook/
    → verify HMAC + dedupe (ProcessedAgentEvent)
    → Celery: process_agent_task
    → GET /api/tasks/{id}/  (agent PAT)
    → filter assignee ∈ AGENT_PROFILE_IDS / AGENT_EMAILS
    → Claude Messages API (or local fallback if no key)
    → PATCH task (append Agent result, optional status Completed)
    → best-effort comment/note on linked account
    → AgentJob row (succeeded | failed | skipped)
```

## Wire-up

1. `INSTALLED_APPS += ["agent_bridge"]`
2. `urlpatterns += [path("api/agent-bridge/", include("agent_bridge.urls"))]`
3. `python manage.py migrate agent_bridge`
4. Create org user for the agent (e.g. `claude-agent@yourco.com`), issue **Personal Access Token**.
5. Env (see `.env.example` keys below).
6. BottleCRM **Settings → Webhooks**: URL `https://YOUR_HOST/api/agent-bridge/webhook/`, format Signed JSON, events `task.created`, `task.updated` (names as your CRM version emits).

## Environment

| Variable | Purpose |
|----------|---------|
| `BOTTLECRM_WEBHOOK_SECRET` | HMAC secret (same style as Lark bridge) |
| `BOTTLECRM_API_BASE` | e.g. `https://api.bottlecrm.io` or self-host origin |
| `BOTTLECRM_AGENT_TOKEN` | PAT of the agent user (`bcrm_pat_…`) |
| `AGENT_PROFILE_IDS` | Comma-separated profile UUIDs treated as the AI employee |
| `AGENT_EMAILS` | Comma-separated emails (default `claude-agent@localhost`) |
| `ANTHROPIC_API_KEY` | Claude API key; if empty, local brain still completes the loop |
| `ANTHROPIC_MODEL` | Default `claude-sonnet-4-20250514` |
| `AGENT_BRIDGE_ENABLED` | `true`/`false` |
| `AGENT_BRIDGE_AUTO_COMPLETE` | Mark task Completed after success |

## Safety

- Agent inherits **only** the PAT user's permissions.
- Prefer a non-admin sales role; do not let the agent delete records.
- Irreversible customer actions (send invoice, mass delete) are out of scope for this worker.
- Revoke PAT to stop the agent immediately.

## Health

`GET /api/agent-bridge/health/` → `{ status, enabled, has_token, has_anthropic }`.
