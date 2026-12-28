# Settings wire-up status

`backend/crm/urls.py` already includes:
- `api/lark-bridge/`
- `api/agent-bridge/`

`backend/crm/settings_crm_lark.py` provides `attach_crm_lark(globals())`.

Add at the **end** of `backend/crm/settings.py`:

```python
from crm.settings_crm_lark import attach_crm_lark
attach_crm_lark(globals())
```

Or append `"lark_bridge"` and `"agent_bridge"` inside `INSTALLED_APPS`.
