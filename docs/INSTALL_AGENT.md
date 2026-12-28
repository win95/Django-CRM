# Install `agent_bridge` (Claude employee)

Already in this fork:

- App code: `backend/agent_bridge/`
- URLs: `path("api/agent-bridge/", include("agent_bridge.urls"))` in `backend/crm/urls.py`
- Env keys: `backend/.env.example` (AGENT_*, ANTHROPIC_*, BOTTLECRM_AGENT_TOKEN, …)

## 1. INSTALLED_APPS

In `backend/crm/settings.py`, ensure:

```python
INSTALLED_APPS = [
    # … existing apps …
    "lark_bridge",   # optional R1 Lark
    "agent_bridge",
]
```

If those two strings are missing, add them (same list as other Django apps).

## 2. Migrate + Celery

```bash
python manage.py migrate agent_bridge
# Celery worker must be running (autodiscover picks up agent_bridge.tasks)
```

## 3. Agent user + PAT

1. Create org user e.g. `claude-agent@yourco.com` (sales role, not admin).
2. **Settings → API Tokens** → create PAT → set `BOTTLECRM_AGENT_TOKEN`.
3. Set `AGENT_EMAILS=claude-agent@yourco.com` and/or `AGENT_PROFILE_IDS=<uuid>`.
4. Set `ANTHROPIC_API_KEY` (optional; without it a local brain still completes the write-back loop).
5. `BOTTLECRM_API_BASE` = your API origin (`https://api.bottlecrm.io` or self-host).
6. `BOTTLECRM_WEBHOOK_SECRET` = same secret configured on the outbound webhook.

## 4. BottleCRM webhook

**Settings → Webhooks**

- URL: `https://<public-host>/api/agent-bridge/webhook/`
- Format: Signed JSON
- Events: `task.created`, `task.updated` (exact names per your CRM version)

## 5. Smoke test

1. `GET /api/agent-bridge/health/` → `enabled`, `has_token`, `has_anthropic`
2. Assign a Task to the agent user with a clear description
3. Worker runs Claude (or local brain) → task description gets `## Agent result` → optional status Completed
4. Check `AgentJob` rows in admin/DB

See [AGENT_EMPLOYEE.md](AGENT_EMPLOYEE.md).
