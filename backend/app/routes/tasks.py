from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.database.models import Task
from app.services.task_service import serialize
router=APIRouter(prefix="/api/tasks",tags=["tasks"])
class StatusInput(BaseModel): status:str
@router.get("")
def list_tasks(db:Session=Depends(get_db)):
    return [serialize(t) for t in db.query(Task).order_by(Task.created_at.desc()).limit(200)]
@router.patch("/{task_id}")
def update_task(task_id:int,data:StatusInput,db:Session=Depends(get_db)):
    if data.status not in {"pending","in_progress","completed","dismissed"}: raise HTTPException(400,"Invalid status")
    t=db.get(Task,task_id)
    if not t: raise HTTPException(404,"Task not found")
    t.status=data.status; db.commit(); db.refresh(t); return serialize(t)
