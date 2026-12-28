from src.db.client import db

def log_action(actor_type, actor_id, action, target=None):
    db().table("audit_logs").insert({
        "actor_type": actor_type,
        "actor_id": actor_id,
        "action": action,
        "target": target,
    }).execute()