from pydantic import BaseModel
from typing import Any, List, Optional
from datetime import datetime

class ImportLogResponse(BaseModel):
    id:                int
    filename:          str
    upload_date:       datetime
    document_type:     str
    status:            str
    processed_records: Optional[int] = 0
    errors:            Optional[Any] = []
    # Denormalized PDF header/footer fields
    uploaded_by:       Optional[str] = None
    account_id:        Optional[str] = None
    trade_date:        Optional[datetime] = None
    note_number:       Optional[str] = None
    broker_name:       Optional[str] = None
    final_balance:     Optional[float] = None
    balance_dc:        Optional[str] = None

    class Config:
        from_attributes = True

class ImportStatusResponse(BaseModel):
    id:                int
    status:            str
    processed_records: Optional[int] = 0
    errors:            Optional[Any] = []
    progress:          int  # 0-100 percentage

    class Config:
        from_attributes = True

class ImportSummaryResponse(BaseModel):
    total_imports:     int
    completed_imports: int
    failed_imports:    int
    pending_imports:   int
    total_records:     int