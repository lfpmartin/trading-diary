import enum
from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, Enum
from sqlalchemy.orm import relationship
from ..database import Base
from .base import TimestampMixin

class TransactionType(enum.Enum):
    BUY = "BUY"
    SELL = "SELL"

class Transaction(Base, TimestampMixin):
    __tablename__ = "transactions"

    id = Column(String(36), primary_key=True) # UUID as String
    brokerage_note_id = Column(Integer, ForeignKey("brokerage_notes.id"), nullable=False)
    
    transaction_type = Column(Enum(TransactionType), nullable=False)
    amount = Column(Numeric(14, 4), nullable=False)
    unit_price = Column(Numeric(14, 4), nullable=False)
    irrf_transaction = Column(Numeric(10, 2), default=0)
    
    asset_raw_name = Column(String(255), nullable=False)
    ticker = Column(String(20), nullable=True)
    market = Column(String(50), nullable=True) # "BMF/Futuros", "Opções", "Mercado à Vista"
    option_type = Column(String(10), nullable=True) # "CALL", "PUT"
    
    # Relationships
    brokerage_note = relationship("BrokerageNote", back_populates="transactions")
