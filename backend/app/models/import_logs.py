from sqlalchemy import Column, Integer, String, DateTime, Enum, JSON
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
    
    # Relationships
    bmf_trades = relationship("BmfTrade", back_populates="import_log")
    options_trades = relationship("OptionsTrade", back_populates="import_log")
    spot_trades = relationship("SpotTrade", back_populates="import_log")
    operations = relationship("Operation", back_populates="import_log")
    raw_pdf_data = relationship("RawPdfData", back_populates="import_log")