from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, JSON
from sqlalchemy.orm import relationship
from ..database import Base
from .base import TimestampMixin
from enum import Enum as PyEnum

class DocumentTypeEnum(PyEnum):
    BMF = "bmf"
    OPTIONS = "options"
    SPOT = "spot"

class ImportStatusEnum(PyEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class ImportLog(Base, TimestampMixin):
    __tablename__ = "import_logs"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    upload_date = Column(DateTime, nullable=False)
    document_type = Column(Enum(DocumentTypeEnum), nullable=False)
    status = Column(Enum(ImportStatusEnum), default=ImportStatusEnum.PENDING)
    processed_records = Column(Integer, default=0)
    errors = Column(JSON, default=list)
    raw_content_hash = Column(String(64), nullable=True)

    # Denormalized fields from PDF header/footer (for quick listing without JOINs)
    uploaded_by   = Column(String(255), nullable=True)   # who uploaded this file
    account_id    = Column(String(100), nullable=True)   # broker client code from PDF header
    trade_date    = Column(DateTime,    nullable=True)   # pregão date (note_date) from PDF header
    note_number   = Column(String(50),  nullable=True)   # nota de corretagem number
    broker_name   = Column(String(255), nullable=True)   # broker name from PDF header
    final_balance = Column(Float,       nullable=True)   # total_liquido_nota from PDF footer
    balance_dc    = Column(String(1),   nullable=True)   # "C" (credit) or "D" (debit)

    # Relationships
    operations = relationship("Operation", back_populates="import_log", cascade="all, delete-orphan")
    
    # New CorrePy models
    brokerage_notes = relationship("BrokerageNote", back_populates="import_log", cascade="all, delete-orphan")