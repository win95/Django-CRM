# crm_lark / Django-CRM fork (win95)

BottleCRM + **Lark** (R1) + **Claude agent employee** (task webhook).

Upstream: [Django-CRM/Django-CRM](https://github.com/Django-CRM/Django-CRM) (MIT).

## Apps

| App | Path | Role |
|-----|------|------|
| `lark_bridge` | `backend/lark_bridge/` | Lead/Deal → Lark Base, deal won/lost notify |
| `agent_bridge` | `backend/agent_bridge/` | Task assigned to AI user → Claude → write back to CRM |

## Docs

- [docs/RELEASE_1.md](docs/RELEASE_1.md) — Lark R1 freeze
- [docs/INSTALL.md](docs/INSTALL.md) — Lark install
- [docs/AGENT_EMPLOYEE.md](docs/AGENT_EMPLOYEE.md) — Claude employee design
- [docs/INSTALL_AGENT.md](docs/INSTALL_AGENT.md) — agent_bridge wire-up

## Endpoints

- `POST /api/lark-bridge/webhook/`
- `POST /api/agent-bridge/webhook/`
- `GET  /api/agent-bridge/health/`
