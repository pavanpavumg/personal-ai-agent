import secrets
from fastapi import APIRouter,Depends,HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel,EmailStr
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.database.models import EmailAccount,ActionApproval
from app.services import gmail_service
from app.services.mcp_client import get_mcp_client
router=APIRouter(tags=["email"])
states=set()
@router.get("/auth/google")
def auth_google():
    try:
        state=secrets.token_urlsafe(24); states.add(state)
        url,_=gmail_service.oauth_flow(state).authorization_url(access_type="offline",prompt="consent")
        return RedirectResponse(url)
    except Exception as e: raise HTTPException(500,str(e))
@router.get("/auth/google/callback")
def auth_callback(state:str,code:str,db:Session=Depends(get_db)):
    if state not in states: raise HTTPException(400,"Invalid OAuth state")
    states.discard(state)
    try:
        flow=gmail_service.oauth_flow(state); flow.fetch_token(code=code)
        row=gmail_service.save_credentials(db,flow.credentials)
        p=gmail_service.profile(db); row.email_address=p.get("emailAddress","connected-account"); db.commit()
        return RedirectResponse("http://localhost:5173/?gmail=connected")
    except Exception as e: raise HTTPException(500,f"OAuth failed: {e}")
@router.get("/auth/status")
def auth_status(db:Session=Depends(get_db)):
    row=db.query(EmailAccount).first()
    return {"connected":bool(row),"email":row.email_address if row else None}
@router.get("/api/email/mcp/status")
async def mcp_status():
    try: return {"connected":True,"tool_count":len(await get_mcp_client().list_tools())}
    except Exception as e: return {"connected":False,"error":str(e)}
@router.get("/api/email/mcp/tools")
async def mcp_tools():
    try: return await get_mcp_client().list_tools()
    except Exception as e: raise HTTPException(503,str(e))
class DraftInput(BaseModel):
    recipient:EmailStr
    subject:str
    body:str
@router.post("/api/email/draft")
def draft(data:DraftInput,db:Session=Depends(get_db)):
    draft_id=secrets.token_urlsafe(18)
    row=ActionApproval(draft_id=draft_id,recipient=str(data.recipient),subject=data.subject,body=data.body)
    db.add(row); db.commit()
    return {"draft_id":draft_id,"recipient":row.recipient,"subject":row.subject,"body":row.body,"status":row.status}
@router.post("/api/email/approve-send/{draft_id}")
def approve_send(draft_id:str,db:Session=Depends(get_db)):
    row=db.query(ActionApproval).filter_by(draft_id=draft_id).first()
    if not row: raise HTTPException(404,"Draft not found")
    if row.status!="awaiting_approval": raise HTTPException(409,"Draft already handled")
    try:
        result=gmail_service.send_message(db,row.recipient,row.subject,row.body)
        row.status="sent"; db.commit(); return {"status":"sent","message_id":result.get("id")}
    except Exception as e: raise HTTPException(502,f"Send failed: {e}")
@router.post("/api/email/reject/{draft_id}")
def reject(draft_id:str,db:Session=Depends(get_db)):
    row=db.query(ActionApproval).filter_by(draft_id=draft_id).first()
    if not row: raise HTTPException(404,"Draft not found")
    row.status="rejected"; db.commit(); return {"status":"rejected"}
