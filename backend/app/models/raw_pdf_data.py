from sqlalchemy import Column, Integer, String, Float, Text, ForeignKey
from sqlalchemy.orm import relationship
from ..database import Base
from .base import TimestampMixin

class RawPdfData(Base, TimestampMixin):
    __tablename__ = "raw_pdf_data"

    id = Column(Integer, primary_key=True, index=True)
    import_log_id = Column(Integer, ForeignKey("import_logs.id"), nullable=False)
    field_name = Column(String(255), nullable=False)  # Name of the extracted field
    field_value = Column(Text, nullable=False)  # Value of the extracted field
    field_type = Column(String(50), nullable=True)  # Type of the field (text, number, date, etc.)
    extraction_confidence = Column(Float, nullable=True)  # Confidence score of the extraction (0.0 to 1.0)
    
    # PDF coordinates for debugging and verification
    page_number = Column(Integer, nullable=True)
    coordinates_x = Column(Float, nullable=True)  # X coordinate on the page
    coordinates_y = Column(Float, nullable=True)  # Y coordinate on the page
    
    # Relationships to specific trade tables
    bmf_trade = relationship("BmfTrade", back_populates="raw_pdf_data")
    options_trade = relationship("OptionsTrade", back_populates="raw_pdf_data")
    spot_trade = relationship("SpotTrade", back_populates="raw_pdf_data")
    
    # Relationship to import log
    import_log = relationship("ImportLog", back_populates="raw_pdf_data")