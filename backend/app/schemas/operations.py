from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class LabelBase(BaseModel):
    name: str
    description: Optional[str] = None
    color_code: str = "#007bff"
    is_active: bool = True

class LabelCreate(LabelBase):
    pass

class LabelResponse(LabelBase):
    id: int

    class Config:
        from_attributes = True

class OperationLegBase(BaseModel):
    asset_symbol: str
    quantity: float
    price: float
    leg_type: str  # "BUY" or "SELL"
    broker_fee: Optional[float] = 0
    total_value: float
    leg_pnl: Optional[float] = None
    transaction_id: Optional[str] = None

class OperationLegResponse(OperationLegBase):
    id: int
    operation_id: int

    class Config:
        from_attributes = True

class OperationBase(BaseModel):
    name: Optional[str] = None
    label: Optional[str] = None
    operation_date: datetime
    total_pnl: Optional[float] = None
    import_log_id: Optional[int] = None
    operation_group_id: Optional[int] = None
    is_complex_operation: bool = False
    strategy_type: Optional[str] = None
    risk_level: Optional[str] = None

class OperationResponse(OperationBase):
    id: int
    legs: List[OperationLegResponse] = []

    class Config:
        from_attributes = True
