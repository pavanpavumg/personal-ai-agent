from fastapi import APIRouter,Depends
from pydantic import BaseModel,Field
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.database.models import Message,Task
from app.services.ai_service import chat_reply
from app.services.task_service import serialize
router=APIRouter(prefix="/api/chat",tags=["chat"])
class ChatInput(BaseModel): message:str=Field(min_length=1,max_length=5000)
@router.get("/messages")
def messages(db:Session=Depends(get_db)):
    return [{"id":m.id,"role":m.role,"content":m.content,"created_at":m.created_at.isoformat()} for m in db.query(Message).order_by(Message.created_at).limit(300)]
@router.post("")
def chat(data:ChatInput,db:Session=Depends(get_db)):
    db.add(Message(role="user",content=data.message)); db.commit()
    tasks=[serialize(t) for t in db.query(Task).order_by(Task.created_at.desc()).limit(30)]
    hist=[{"role":m.role,"content":m.content} for m in db.query(Message).order_by(Message.created_at.desc()).limit(10)]
    reply=chat_reply(data.message,tasks,list(reversed(hist)))
    db.add(Message(role="assistant",content=reply)); db.commit()
    return {"reply":reply}
