from sqlalchemy import Column, Integer, String, Date, Numeric, ForeignKey
from sqlalchemy.orm import relationship
from ..database import Base
from .base import TimestampMixin

class BrokerageNote(Base, TimestampMixin):
    __tablename__ = "brokerage_notes"

    id = Column(Integer, primary_key=True, index=True)
    import_log_id = Column(Integer, ForeignKey("import_logs.id"), nullable=True)
    reference_id = Column(String(50), nullable=False)  # Número da nota
    reference_date = Column(Date, nullable=False)      # Data do pregão
    broker_cnpj = Column(String(18), nullable=False)   # Para identificação da corretora
    broker_name = Column(String(255), nullable=True)   # Added for usability
    
    # Costs
    settlement_fee = Column(Numeric(10, 2), default=0) # Taxa de liquidação
    registration_fee = Column(Numeric(10, 2), default=0) # Taxa de registro
    emoluments = Column(Numeric(10, 2), default=0)       # Emolumentos B3
    operational_fee = Column(Numeric(10, 2), default=0)  # Taxa operacional/corretagem
    irrf_total = Column(Numeric(10, 2), default=0)       # IRRF total
    total_costs = Column(Numeric(10, 2), default=0)      # Soma de todas as taxas
    
    # Aggregated fields requested for the UI
    total_b3_fees = Column(Numeric(10, 2), default=0)    # Sum of B3/CBLC costs
    total_broker_fees = Column(Numeric(10, 2), default=0) # Sum of brokerage/custody
    total_taxes = Column(Numeric(10, 2), default=0)       # Sum of IRRF/ISS

    # Relationships
    import_log = relationship("ImportLog", back_populates="brokerage_notes")
    transactions = relationship("Transaction", back_populates="brokerage_note", cascade="all, delete-orphan")
