# Install `lark_bridge`

## Already forked

This repo is a fork of [Django-CRM/Django-CRM](https://github.com/Django-CRM/Django-CRM) with `backend/lark_bridge/`.

## Wire Django

1. In `backend/crm/settings.py`, add `"lark_bridge"` to `INSTALLED_APPS` (near `webhooks`).

2. In `backend/crm/urls.py`:

```python
path("api/lark-bridge/", include("lark_bridge.urls")),
```

3. Environment (see also `.env.example` at repo root from the bridge commit):

```bash
LARK_APP_ID=
LARK_APP_SECRET=
LARK_BASE_APP_TOKEN=
LARK_LEADS_TABLE_ID=
LARK_OPPS_TABLE_ID=
LARK_SALES_CHAT_ID=          # optional
BOTTLECRM_WEBHOOK_SECRET=
LARK_API_BASE=https://open.larksuite.com
```

4. Migrate:

```bash
cd backend && python manage.py migrate lark_bridge
```

5. Lark Base: add app as collaborator. Tables **Leads** and **Opportunities** with fields including **BottleCRM_ID** (Text), **Active** (Checkbox), plus Name/Email/Phone/Status/Source or Name/Stage/Amount/Currency.

6. BottleCRM UI → Settings → Webhooks:

- URL: `https://YOUR_HOST/api/lark-bridge/webhook/`
- Format: Signed JSON
- Events: `lead.created`, `lead.updated`, `lead.deleted`, `deal.created`, `deal.updated`, `deal.deleted`, `deal.won`, `deal.lost`
- Copy secret → `BOTTLECRM_WEBHOOK_SECRET`

URL must be public HTTPS on port 443.
