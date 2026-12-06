from datetime import datetime, timedelta, UTC

TTL = timedelta(hours=24)  # 24h

# Fields that must not be deleted (personal user settings)
SAFE_KEYS = {"lang", "country", "region"}

async def cleanup_user_data(context):
    now = datetime.now(UTC)

    store = context.application.user_data  # { user_id: { ... } }
    to_delete_users = []

    for user_id, data in store.items():

        ts = data.get("_ts")
        if not ts:
            # set the timestamp when missing
            data["_ts"] = now
            continue

        # when the user has been inactive longer than the TTL
        if now - ts > TTL:
            to_delete_users.append(user_id)
            continue

        # 🔥 partial cleanup for active sessions:
        # remove temporary data while preserving language and country
        keys_to_remove = [
            key for key in data.keys()
            if key not in SAFE_KEYS and key not in ("_ts",)
        ]

        for key in keys_to_remove:
            data.pop(key, None)

    # Delete fully expired user_data
    for uid in to_delete_users:
        store.pop(uid, None)

    if to_delete_users:
        print(f"[AutoClean] Removed {len(to_delete_users)} expired sessions")
