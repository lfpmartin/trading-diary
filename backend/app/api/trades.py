from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from ..database import get_db
from ..models.bmf_trades import BmfTradeHeader, BmfTrade, BmfTradeFooter
from ..models.options_trades import OptionsTradeHeader, OptionsTrade, OptionsTradeFooter
from ..models.spot_trades import SpotTradeHeader, SpotTrade, SpotTradeFooter

router = APIRouter()

@router.get("/bmf")
async def get_bmf_trades(
    skip: int = 0, 
    limit: int = 100, 
    db: AsyncSession = Depends(get_db)
):
    """Get BMF/Futures trades"""
    result = await db.execute(  
        BmfTrade.__table__.select().offset(skip).limit(limit)
    )
    trades = result.scalars().all()
    return trades

@router.get("/options")
async def get_options_trades(
    skip: int = 0, 
    limit: int = 100, 
    db: AsyncSession = Depends(get_db)
):
    """Get Options trades"""
    result = await db.execute(
        OptionsTrade.__table__.select().offset(skip).limit(limit)
    )
    trades = result.scalars().all()
    return trades

@router.get("/spot")
async def get_spot_trades(
    skip: int = 0, 
    limit: int = 100, 
    db: AsyncSession = Depends(get_db)
):
    """Get SPOT/Stocks trades"""
    result = await db.execute(
        SpotTrade.__table__.select().offset(skip).limit(limit)
    )
    trades = result.scalars().all()
    return trades

@router.get("/all")
async def get_all_trades(
    skip: int = 0, 
    limit: int = 100, 
    db: AsyncSession = Depends(get_db)
):
    """Get all trades from all document types"""
    # Get BMF trades
    bmf_result = await db.execute(
        BmfTrade.__table__.select().offset(skip).limit(limit)
    )
    bmf_trades = bmf_result.scalars().all()
    
    # Get Options trades
    options_result = await db.execute(
        OptionsTrade.__table__.select().offset(skip).limit(limit)
    )
    options_trades = options_result.scalars().all()
    
    # Get SPOT trades
    spot_result = await db.execute(
        SpotTrade.__table__.select().offset(skip).limit(limit)
    )
    spot_trades = spot_result.scalars().all()
    
    return {
        "bmf_trades": bmf_trades,
        "options_trades": options_trades,
        "spot_trades": spot_trades
    }
