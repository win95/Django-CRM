"""crm_lark app registration helper.

In settings.py after INSTALLED_APPS is defined:

    from crm.settings_crm_lark import attach_crm_lark
    attach_crm_lark(globals())

Or append "lark_bridge" and "agent_bridge" directly to INSTALLED_APPS.
"""

CRM_LARK_APPS = ("lark_bridge", "agent_bridge")


def attach_crm_lark(g: dict) -> None:
    apps = list(g.get("INSTALLED_APPS") or [])
    for name in CRM_LARK_APPS:
        if name not in apps:
            apps.append(name)
    g["INSTALLED_APPS"] = apps
