import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from backend.database.session import Base

class CommandHistory(Base):
    __tablename__ = "command_history"

    id = Column(Integer, primary_key=True, index=True)
    command_text = Column(String(500), nullable=False)
    intent = Column(String(100), nullable=True)
    status = Column(String(50), default="pending")  # pending, executing, success, failed, security_blocked
    response_text = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class MemoryRecord(Base):
    __tablename__ = "memory_records"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(150), unique=True, index=True, nullable=False)
    value = Column(Text, nullable=False)  # JSON formatted or raw text
    category = Column(String(50), nullable=False)  # short_term, long_term, episodic, semantic
    meta_data = Column(Text, nullable=True)  # JSON metadata (e.g. usage statistics)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

class WorkflowRule(Base):
    __tablename__ = "workflow_rules"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), unique=True, nullable=False)
    trigger_text = Column(String(250), nullable=False)  # e.g., "Çalışma ortamımı hazırla"
    steps_json = Column(Text, nullable=False)  # JSON string representation of list of steps
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
