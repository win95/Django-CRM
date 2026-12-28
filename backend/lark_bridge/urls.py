from django.urls import path

from lark_bridge import views

urlpatterns = [
    path("webhook/", views.webhook, name="lark_bridge_webhook"),
    path("health/", views.health, name="lark_bridge_health"),
]
