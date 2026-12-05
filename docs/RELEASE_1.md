# Release 1 — Feature freeze

## Goal

One-way operational sync: **BottleCRM → Lark Base** for Leads and Opportunities (Deals), plus **deal won/lost group notification**. No reverse write of stage/amount from Lark. No Approval. No Form → Lead (R2).

## Use BottleCRM as-is

| Capability | Module | R1 use |
|------------|--------|--------|
| Lead CRUD | `leads` | Webhook `lead.created/updated/deleted` |
| Opportunity / deal | `opportunity` | `deal.created/updated/deleted/won/lost` |
| Signed outbound webhooks | `webhooks` | Transport to `lark_bridge` |
| Celery | `crm.celery` | Async upsert + notify |

## In scope

1. Webhook receiver: HMAC verify, 5-minute skew, dedup by event id, 2xx after enqueue
2. Idempotent upsert to Lark Base (Leads + Opportunities) by `BottleCRM_ID`
3. Soft-deactivate on delete (`Active = false`)
4. Won/Lost text to Sales chat (notify failure does not undo upsert)
5. Env config + `RecordMap` / `ProcessedEvent` models

## Out of scope (R2+)

- Lark Form → `POST /api/leads/`
- Approval for large deals
- Two-way stage sync
- Contact/Account Base tables
- Task sync

## Architecture

```
BottleCRM webhooks --signed POST--> lark_bridge.views.webhook
                                      ├─ verify + dedup
                                      └─ Celery process_webhook_event
                                           ├─ bitable upsert
                                           └─ optional IM notify
```

## Acceptance

- [ ] Create lead → one Base row with `BottleCRM_ID`
- [ ] Update lead → same row, no duplicate
- [ ] Delete → Active=false
- [ ] Deal won → group message
- [ ] Replay same event id → no double-write
- [ ] Bad signature → 401, no enqueue
