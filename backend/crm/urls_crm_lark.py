"""crm_lark URL routes, kept out of upstream ``crm.urls``.

Mounted from ``LarkBridgeConfig.ready`` so ``backend/crm/urls.py`` can stay
identical to upstream and future upstream merges do not conflict here.
"""

from django.urls import include, path

CRM_LARK_URLPATTERNS = (
    path("api/lark-bridge/", include("lark_bridge.urls")),
    path("api/agent-bridge/", include("agent_bridge.urls")),
)

# Anonymous health probes and signature-checked webhooks. Exact paths only.
CRM_LARK_RLS_EXEMPT_EXACT_PATHS = (
    "/api/agent-bridge/health/",
    "/api/agent-bridge/webhook/",
    "/api/lark-bridge/health/",
    "/api/lark-bridge/webhook/",
)


def _pattern_key(pattern) -> str:
    return str(getattr(pattern, "pattern", pattern))


def attach_crm_lark_urls(urlpatterns) -> None:
    existing = {_pattern_key(p) for p in urlpatterns}
    for pattern in CRM_LARK_URLPATTERNS:
        key = _pattern_key(pattern)
        if key not in existing:
            urlpatterns.append(pattern)
            existing.add(key)


def attach_crm_lark_rls_exemptions() -> None:
    from common.middleware.rls_context import RequireOrgContext

    paths = list(RequireOrgContext.EXEMPT_EXACT_PATHS)
    for path_ in CRM_LARK_RLS_EXEMPT_EXACT_PATHS:
        if path_ not in paths:
            paths.append(path_)
    RequireOrgContext.EXEMPT_EXACT_PATHS = paths


def attach_crm_lark_runtime() -> None:
    """Mount bridge routes and exempt their anonymous endpoints."""
    from crm.urls import urlpatterns

    attach_crm_lark_urls(urlpatterns)
    attach_crm_lark_rls_exemptions()
