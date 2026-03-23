from pydantic import BaseModel
from typing import Optional

class LabelBase(BaseModel):
    name: str
    description: Optional[str] = None
    color_code: str = "#007bff"
    is_active: bool = True

class LabelCreate(LabelBase):
    label_category_id: Optional[int] = None

class LabelResponse(LabelBase):
    id: int
    label_category_id: Optional[int] = None

    class Config:
        from_attributes = True

class LabelCategoryBase(BaseModel):
    name: str
    description: Optional[str] = None

class LabelCategoryResponse(LabelCategoryBase):
    id: int

    class Config:
        from_attributes = True
