# Install `agent_bridge` on the Django-CRM fork

```python
# settings / INSTALLED_APPS
INSTALLED_APPS = [
    # ...
    "lark_bridge",   # optional R1
    "agent_bridge",
]
```

```python
# urls.py
urlpatterns += [
    path("api/lark-bridge/", include("lark_bridge.urls")),
    path("api/agent-bridge/", include("agent_bridge.urls")),
]
```

```bash
python manage.py migrate agent_bridge
```

Celery worker must import `agent_bridge.tasks` (default autodiscover on installed apps is enough).

Point BottleCRM outbound webhook at:

`https://<public-host>/api/agent-bridge/webhook/`
