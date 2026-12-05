# crm_lark

BottleCRM (Django-CRM) + **Lark** integration. Release 1: one-way **Lead / Opportunity → Lark Base**, optional **deal won/lost** group notify.

Upstream product: [Django-CRM/Django-CRM](https://github.com/Django-CRM/Django-CRM) (MIT).

This repository is a **fork** of BottleCRM with the `backend/lark_bridge/` Django app for Release 1.

See **[docs/RELEASE_1.md](docs/RELEASE_1.md)** for feature freeze and **[docs/INSTALL.md](docs/INSTALL.md)** to wire the app.

## Release 1 scope

**In:** lead/deal upsert to Lark Base by `BottleCRM_ID`, HMAC webhook verify, Celery worker, won/lost group text.

**Out:** Form → Lead, Approval, two-way stage sync.
