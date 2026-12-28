from django.urls import path

from agent_bridge import views

urlpatterns = [
    path("webhook/", views.webhook, name="agent_bridge_webhook"),
    path("health/", views.health, name="agent_bridge_health"),
]
