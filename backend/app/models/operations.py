from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from ..database import Base
from .base import TimestampMixin

class Operation(Base, TimestampMixin):
    __tablename__ = "operations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=True)  # Custom operation name
    label = Column(String(100), nullable=True)  # Operation label
    operation_date = Column(DateTime, nullable=False)
    total_pnl = Column(Float, nullable=True)  # Total P&L for the operation
    import_log_id = Column(Integer, ForeignKey("import_logs.id"), nullable=True)
    
    # Operation grouping logic
    operation_group_id = Column(Integer, nullable=True)  # Group related operations
    is_complex_operation = Column(Boolean, default=False)  # Whether this is a complex multi-leg operation
    
    # Strategy and risk management
    strategy_type = Column(String(100), nullable=True)  # "Iron Condor", "Straddle", etc.
    risk_level = Column(String(50), nullable=True)  # "low", "medium", "high"
    
    # Relationships
    import_log = relationship("ImportLog", back_populates="operations")
    legs = relationship("OperationLeg", back_populates="operation")
    labels = relationship("OperationLabel", back_populates="operation")

class OperationLeg(Base, TimestampMixin):
    __tablename__ = "operation_legs"

    id = Column(Integer, primary_key=True, index=True)
    operation_id = Column(Integer, ForeignKey("operations.id"), nullable=False)
    asset_symbol = Column(String(50), nullable=False)  # Asset symbol (e.g., "VWDOJ26", "BOVAC182W")
    quantity = Column(Float, nullable=False)
    price = Column(Float, nullable=False)
    leg_type = Column(String(10), nullable=False)  # "BUY" or "SELL"
    broker_fee = Column(Float, nullable=True)
    total_value = Column(Float, nullable=False)
    leg_pnl = Column(Float, nullable=True)  # P&L for this specific leg
    
    # Links to specific trade tables
    bmf_trade_id = Column(Integer, ForeignKey("bmf_trades.id"), nullable=True)
    options_trade_id = Column(Integer, ForeignKey("options_trades.id"), nullable=True)
    spot_trade_id = Column(Integer, ForeignKey("spot_trades.id"), nullable=True)
    
    # Relationships
    operation = relationship("Operation", back_populates="legs")
    bmf_trade = relationship("BmfTrade")
    options_trade = relationship("OptionsTrade")
    spot_trade = relationship("SpotTrade")