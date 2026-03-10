from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from ..database import Base
from .base import TimestampMixin

class LabelCategory(Base, TimestampMixin):
    __tablename__ = "label_categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(String(255), nullable=True)
    
    # Relationships
    labels = relationship("Label", back_populates="category")

class Label(Base, TimestampMixin):
    __tablename__ = "labels"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(String(255), nullable=True)
    color_code = Column(String(7), nullable=False, default="#007bff")  # Hex color code
    label_category_id = Column(Integer, ForeignKey("label_categories.id"), nullable=True)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    category = relationship("LabelCategory", back_populates="labels")
    operation_labels = relationship("OperationLabel", back_populates="label")

class OperationLabel(Base, TimestampMixin):
    __tablename__ = "operation_labels"

    id = Column(Integer, primary_key=True, index=True)
    operation_id = Column(Integer, ForeignKey("operations.id"), nullable=False)
    label_id = Column(Integer, ForeignKey("labels.id"), nullable=False)
    
    # Relationships
    operation = relationship("Operation", back_populates="labels")
    label = relationship("Label", back_populates="operation_labels")