from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class ImportLogResponse(BaseModel):
    id: int
    filename: str
    upload_date: datetime
    document_type: str
    status: str
    processed_records: int
    errors: Optional[List[dict]] = []

class ImportStatusResponse(BaseModel):
    id: int
    status: str
    processed_records: int
    errors: Optional[List[dict]] = []
    progress: int  # 0-100 percentage

class ImportSummaryResponse(BaseModel):
    total_imports: int
    completed_imports: int
    failed_imports: int
    pending_imports: int
    total_records: int