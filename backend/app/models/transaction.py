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
    settlement_fee = Column(Numeric(10, 2), default=0)
    registration_fee = Column(Numeric(10, 2), default=0)
    emoluments = Column(Numeric(10, 2), default=0)
    operational_fee = Column(Numeric(10, 2), default=0)
    
    # Aggregated fields requested for the UI (Distributed proportionally)
    total_b3_fees = Column(Numeric(10, 2), default=0)    # Sum of B3/CBLC costs (distributed)
    total_broker_fees = Column(Numeric(10, 2), default=0) # Sum of brokerage/custody (distributed)
    total_taxes = Column(Numeric(10, 2), default=0)       # Sum of IRRF/ISS (distributed)
    
    asset_raw_name = Column(String(255), nullable=False)
    ticker = Column(String(20), nullable=True)
    market = Column(String(50), nullable=True) # "BMF/Futuros", "Opções", "Mercado à Vista"
    
    # Relationships
    brokerage_note = relationship("BrokerageNote", back_populates="transactions")

    __mapper_args__ = {
        'polymorphic_on': market,
        'polymorphic_identity': 'transaction'
    }

class SpotTransaction(Transaction):
    __tablename__ = "spot_transactions"
    
    id = Column(String(36), ForeignKey('transactions.id'), primary_key=True)
    
    __mapper_args__ = {
        'polymorphic_identity': 'Mercado à Vista'
    }

class OptionsTransaction(Transaction):
    __tablename__ = "options_transactions"
    
    id = Column(String(36), ForeignKey('transactions.id'), primary_key=True)
    option_type = Column(String(10), nullable=True) # "CALL", "PUT"
    security = Column(String(20), nullable=True) # Underlying security
    
    __mapper_args__ = {
        'polymorphic_identity': 'Opções'
    }

class BMFTransaction(Transaction):
    __tablename__ = "bmf_transactions"
    
    id = Column(String(36), ForeignKey('transactions.id'), primary_key=True)
    
    __mapper_args__ = {
        'polymorphic_identity': 'BMF/Futuros'
    }
