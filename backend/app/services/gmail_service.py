import base64, json
from email.utils import parseaddr
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from app.config import get_settings
from app.database.models import EmailAccount

def oauth_flow(state=None):
    s=get_settings()
    if not s.google_client_id or not s.google_client_secret: raise RuntimeError("Configure Google OAuth credentials")
    cfg={"web":{"client_id":s.google_client_id,"client_secret":s.google_client_secret,
      "auth_uri":"https://accounts.google.com/o/oauth2/auth","token_uri":"https://oauth2.googleapis.com/token",
      "redirect_uris":[s.google_redirect_uri]}}
    f=Flow.from_client_config(cfg,scopes=s.scopes,state=state); f.redirect_uri=s.google_redirect_uri
    return f

def save_credentials(db,creds):
    row=db.query(EmailAccount).first()
    if row: row.token_json=creds.to_json()
    else: row=EmailAccount(token_json=creds.to_json()); db.add(row)
    db.commit(); db.refresh(row); return row

def credentials(db):
    row=db.query(EmailAccount).first()
    return Credentials.from_authorized_user_info(json.loads(row.token_json)) if row else None

def service(db):
    c=credentials(db)
    if not c: raise RuntimeError("Gmail not connected; visit /auth/google")
    return build("gmail","v1",credentials=c,cache_discovery=False)

def profile(db): return service(db).users().getProfile(userId="me").execute()
def history_ids(db,start):
    api=service(db)
    if not start:
        p=api.users().getProfile(userId="me").execute(); return [],str(p["historyId"])
    r=api.users().history().list(userId="me",startHistoryId=start,historyTypes=["messageAdded"],maxResults=100).execute()
    ids=[m["message"]["id"] for h in r.get("history",[]) for m in h.get("messagesAdded",[]) if m.get("message",{}).get("id")]
    return list(dict.fromkeys(ids)),str(r.get("historyId",start))
def get_message(db,mid): return service(db).users().messages().get(userId="me",id=mid,format="full").execute()
def parse_message(raw):
    headers={x["name"].lower():x["value"] for x in raw.get("payload",{}).get("headers",[])}
    chunks=[]
    def walk(part):
        data=part.get("body",{}).get("data")
        if data and part.get("mimeType") in ("text/plain",""):
            try: chunks.append(base64.urlsafe_b64decode(data+"==").decode("utf-8","replace"))
            except Exception: pass
        for child in part.get("parts",[]): walk(child)
    walk(raw.get("payload",{}))
    return {"id":raw.get("id"),"thread_id":raw.get("threadId"),
      "sender":parseaddr(headers.get("from",""))[1] or headers.get("from",""),
      "recipient":headers.get("to",""),"subject":headers.get("subject","(no subject)"),
      "body":"\n".join(chunks),"internal_date":raw.get("internalDate")}
def send_message(db,to,subject,body):
    from email.mime.text import MIMEText
    msg=MIMEText(body); msg["to"]=to; msg["subject"]=subject
    raw=base64.urlsafe_b64encode(msg.as_bytes()).decode()
    return service(db).users().messages().send(userId="me",body={"raw":raw}).execute()
