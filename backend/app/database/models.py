from datetime import datetime, timezone
from sqlalchemy import String, Text, DateTime, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.database import Base
def now(): return datetime.now(timezone.utc)

class EmailAccount(Base):
    __tablename__="email_accounts"
    id: Mapped[int]=mapped_column(primary_key=True)
    email_address: Mapped[str]=mapped_column(String(320),default="connected-account")
    token_json: Mapped[str]=mapped_column(Text)
    history_id: Mapped[str|None]=mapped_column(String(100),nullable=True)

class Email(Base):
    __tablename__="emails"
    id: Mapped[int]=mapped_column(primary_key=True)
    gmail_message_id: Mapped[str]=mapped_column(String(255),unique=True,index=True)
    thread_id: Mapped[str|None]=mapped_column(String(255),nullable=True,index=True)
    sender: Mapped[str]=mapped_column(String(500),default="")
    recipient: Mapped[str]=mapped_column(String(500),default="")
    subject: Mapped[str]=mapped_column(String(1000),default="")
    body: Mapped[str]=mapped_column(Text,default="")
    received_at: Mapped[datetime|None]=mapped_column(DateTime(timezone=True),nullable=True)

class Task(Base):
    __tablename__="tasks"
    __table_args__=(UniqueConstraint("dedupe_key",name="uq_task_dedupe"),)
    id: Mapped[int]=mapped_column(primary_key=True)
    title: Mapped[str]=mapped_column(String(500))
    description: Mapped[str]=mapped_column(Text,default="")
    email_id: Mapped[int|None]=mapped_column(ForeignKey("emails.id"),nullable=True)
    gmail_thread_id: Mapped[str|None]=mapped_column(String(255),nullable=True)
    sender: Mapped[str]=mapped_column(String(500),default="")
    deadline: Mapped[str|None]=mapped_column(String(100),nullable=True)
    priority: Mapped[str]=mapped_column(String(20),default="medium")
    status: Mapped[str]=mapped_column(String(30),default="pending")
    dedupe_key: Mapped[str]=mapped_column(String(700))
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now)
    source_email=relationship("Email")

class Message(Base):
    __tablename__="messages"
    id: Mapped[int]=mapped_column(primary_key=True)
    role: Mapped[str]=mapped_column(String(20))
    content: Mapped[str]=mapped_column(Text)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now)

class ActionApproval(Base):
    __tablename__="action_approvals"
    id: Mapped[int]=mapped_column(primary_key=True)
    draft_id: Mapped[str]=mapped_column(String(100),unique=True)
    recipient: Mapped[str]=mapped_column(String(500))
    subject: Mapped[str]=mapped_column(String(1000))
    body: Mapped[str]=mapped_column(Text)
    status: Mapped[str]=mapped_column(String(30),default="awaiting_approval")
