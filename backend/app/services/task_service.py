import hashlib
from sqlalchemy.exc import IntegrityError
from app.database.models import Task
from app.services.ai_service import analyze_email
from app.websocket.manager import manager

def serialize(t):
    return {"id":t.id,"title":t.title,"description":t.description,"email_id":t.email_id,
      "gmail_thread_id":t.gmail_thread_id,"sender":t.sender,"deadline":t.deadline,
      "priority":t.priority,"status":t.status,"created_at":t.created_at.isoformat() if t.created_at else None}

async def process_email(db,email):
    a=analyze_email(email.subject,email.sender,email.body)
    if not a.actionable or not a.task_title: return None
    key=hashlib.sha256(f"{email.gmail_message_id}:{a.task_title.lower()}".encode()).hexdigest()
    t=Task(title=a.task_title,description=a.task_description or a.reason,email_id=email.id,
      gmail_thread_id=email.thread_id,sender=email.sender,deadline=a.deadline,
      priority=a.priority,status="pending",dedupe_key=key)
    db.add(t)
    try: db.commit(); db.refresh(t)
    except IntegrityError: db.rollback(); return None
    await manager.broadcast({"type":"proactive_task","task":serialize(t),"message":f"I found an actionable email: {t.title}"})
    return t
