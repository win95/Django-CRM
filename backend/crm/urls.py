from django.conf import settings
from django.contrib import admin
from django.urls import include, path, register_converter
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

from common.converter import UUIDConverter
from common.views import LoginView, google_login, google_login_mobile
from common.views.auth_views import LogoutView as views  # noqa: F401 — used below
from common import views as common_views

register_converter(UUIDConverter, "uuid")

app_name = "crm"

urlpatterns = [
    path("auth/google/", google_login, name="google_login"),
    path("auth/google-mobile/", google_login_mobile, name="google_login_mobile"),
    path("auth/login/", LoginView.as_view(), name="login"),
    path("api/", include("common.app_urls", namespace="common_urls")),
    path(
        "api/interactions/",
        include("interactions.urls", namespace="api_interactions"),
    ),
    # Public help-center. Anonymous on purpose: the catalogue is the product.
    path(
        "api/public/help/", include("cases.help_center_urls", namespace="public_help")
    ),
    path("api/public/", include("invoices.public_urls", namespace="public_invoices")),
    # Public web-form submit. Anonymous: a visitor holds a key, not a session.
    # The view resolves the org from the form id before touching any org-scoped
    # table, so they read correctly under a non-superuser role.
    path(
        "api/public/forms/",
        include("webforms.public_urls", namespace="public_webforms"),
    ),
    # Public lead webhook. Anonymous: a sender holds a key, not a session. The
    # view resolves the org from the intake id before any org-scoped read; see
    # leads/views/intake_public_views.py.
    path(
        "api/public/leads/",
        include("leads.public_urls", namespace="public_leads"),
    ),
    # Customer self-service portal. Its own credential realm: sign-in under
    # /api/portal/login/ is anonymous, everything else needs a portal token
    # that GetProfileAndOrg refuses anywhere outside this prefix.
    path("api/portal/", include("common.portal_urls", namespace="portal")),
    path(
        "logout/", views.LogoutView.as_view(), {"next_page": "/login/"}, name="logout"
    ),
    # crm_lark: Lark Base sync + Claude agent employee
    path("api/lark-bridge/", include("lark_bridge.urls")),
    path("api/agent-bridge/", include("agent_bridge.urls")),
    path("admin/", admin.site.urls),
    path("schema/", SpectacularAPIView.as_view(), name="schema"),
    # Optional UI:
    path(
        "swagger-ui/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path(
        "api/schema/redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc",
    ),
]


if settings.DEBUG:
    from django.contrib.staticfiles.urls import staticfiles_urlpatterns

    urlpatterns += staticfiles_urlpatterns()

    # MEDIA_ROOT is deliberately NOT served here.
    #
    # It used to be, and the only thing in front of it was RLSContextMiddleware,
    # which asks for *an* org context rather than *the* org. That answered 200
    # with the file to any signed-in user of any tenant, while the record's own
    # endpoint answered the same caller 404. Every uploaded file in the system
    # sat behind it: documents, and lead, deal, ticket and task attachments.
    #
    # Nothing needs it any more. Files are reached through
    # `/api/documents/<id>/download/` and `/api/attachments/<id>/download/`,
    # each gated by the record's own read predicate, and no client builds a
    # storage path. The one remaining server-side reader of MEDIA_ROOT is the
    # invoice PDF renderer, which opens the org logo off the filesystem rather
    # than over HTTP (see `invoices/pdf.py`).
    #
    # This only closes dev. In production MEDIA_URL points straight at the S3
    # bucket and Django is not in the request path at all, so the exposure
    # there is whatever the bucket policy says.
