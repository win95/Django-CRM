from django.apps import AppConfig


class LarkBridgeConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "lark_bridge"
    label = "lark_bridge"
    verbose_name = "Lark Bridge"

    def ready(self):
        # Keep upstream crm/urls.py and rls_context.py untouched.
        from crm.urls_crm_lark import attach_crm_lark_runtime

        attach_crm_lark_runtime()
