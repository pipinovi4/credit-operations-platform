from datetime import datetime

def format_apps(apps: list[dict]) -> str:
    if not apps:
        return "You do not have any applications yet ✅"

    lines = [f"Your applications: {len(apps)} total\n"]
    for i, a in enumerate(apps, 1):
        app_id = a.get("id")
        data = a.get("data") or {}
        full_name = data.get("full_name", "—")
        phone = data.get("phone", "—")
        email = data.get("email", "—")

        # To display the application access code (data.access_code)
        code = data.get("access_code")

        lines.append(
            f"{i}) ID: `{app_id}`\n"
            f"   👤 {full_name}\n"
            f"   📞 {phone}\n"
            f"   ✉️ {email}\n"
            + (f"   🔑 code: {code}\n" if code else "") +
            ""
        )

    return "\n".join(lines)
