import asyncio
from datetime import datetime,timezone
from app.config import get_settings
from app.database.database import SessionLocal
from app.database.models import Email,EmailAccount
from app.services.gmail_service import history_ids,get_message,parse_message
from app.services.mcp_client import get_mcp_client
from app.services.task_service import process_email

async def monitor_once():
    db=SessionLocal()
    try:
        account=db.query(EmailAccount).first()
        if not account: return
        ids,new_history=history_ids(db,account.history_id)
        account.history_id=new_history; db.commit()
        # Verify the configured MCP server and its real discovered tools.
        # Gmail history synchronization obtains changed message IDs; this starter
        # currently fetches message bodies with Gmail API. Map the chosen server's
        # discovered MCP read tool schema here for MCP-only retrieval.
        await get_mcp_client().list_tools()
        for mid in ids:
            if db.query(Email).filter_by(gmail_message_id=mid).first(): continue
            raw=get_message(db,mid); data=parse_message(raw)
            received=datetime.fromtimestamp(int(data["internal_date"])/1000,tz=timezone.utc) if data["internal_date"] else None
            row=Email(gmail_message_id=data["id"],thread_id=data["thread_id"],sender=data["sender"],
              recipient=data["recipient"],subject=data["subject"],body=data["body"],received_at=received)
            db.add(row); db.commit(); db.refresh(row)
            await process_email(db,row)
    finally: db.close()

async def monitor_loop():
    seconds=max(15,get_settings().gmail_poll_seconds)
    while True:
        try: await monitor_once()
        except Exception as e: print(f"[monitor] {type(e).__name__}: {e}")
        await asyncio.sleep(seconds)
