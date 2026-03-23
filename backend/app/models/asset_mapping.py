from sqlalchemy import Column, Integer, String
from ..database import Base
from .base import TimestampMixin

class AssetMapping(Base, TimestampMixin):
    __tablename__ = "asset_mapping"

    id = Column(Integer, primary_key=True, index=True)
    raw_name = Column(String(255), unique=True, index=True, nullable=False)
    ticker = Column(String(20), nullable=False)
    cnpj = Column(String(18), nullable=True)
