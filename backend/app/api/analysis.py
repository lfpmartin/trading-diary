from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from sqlalchemy import func, and_, or_
from ..database import get_db
from ..models.bmf_trades import BmfTrade
from ..models.options_trades import OptionsTrade
from ..models.spot_trades import SpotTrade
from ..models.operations import Operation
from ..models.labels import Label

router = APIRouter()

@router.get("/daily")
async def get_daily_pnl(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get daily P&L analysis"""
    # Get all trades from all document types
    bmf_result = await db.execute(BmfTrade.__table__.select())
    bmf_trades = bmf_result.scalars().all()
    
    options_result = await db.execute(OptionsTrade.__table__.select())
    options_trades = options_result.scalars().all()
    
    spot_result = await db.execute(SpotTrade.__table__.select())
    spot_trades = spot_result.scalars().all()
    
    # Calculate daily P&L
    daily_pnl = {}
    
    for trade in bmf_trades + options_trades + spot_trades:
        trade_date = trade.trade_date
        if trade_date not in daily_pnl:
            daily_pnl[trade_date] = 0
        daily_pnl[trade_date] += trade.net_pnl or 0
    
    return {"daily_pnl": daily_pnl}

@router.get("/monthly")
async def get_monthly_pnl(
    year: Optional[int] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get monthly P&L analysis"""
    current_year = datetime.now().year
    target_year = year or current_year
    
    # Get all trades from all document types
    bmf_result = await db.execute(BmfTrade.__table__.select())
    bmf_trades = bmf_result.scalars().all()
    
    options_result = await db.execute(OptionsTrade.__table__.select())
    options_trades = options_result.scalars().all()
    
    spot_result = await db.execute(SpotTrade.__table__.select())
    spot_trades = spot_result.scalars().all()
    
    # Calculate monthly P&L
    monthly_pnl = {i: 0 for i in range(1, 13)}
    
    for trade in bmf_trades + options_trades + spot_trades:
        if trade.trade_date.year == target_year:
            month = trade.trade_date.month
            monthly_pnl[month] += trade.net_pnl or 0
    
    return {"year": target_year, "monthly_pnl": monthly_pnl}

@router.get("/operations")
async def get_operations_performance(
    db: AsyncSession = Depends(get_db)
):
    """Get operations performance analysis"""
    result = await db.execute(Operation.__table__.select())
    operations = result.scalars().all()
    
    performance = {
        "total_operations": len(operations),
        "total_pnl": sum(op.total_pnl or 0 for op in operations),
        "average_pnl": sum(op.total_pnl or 0 for op in operations) / len(operations) if operations else 0,
        "winning_operations": len([op for op in operations if (op.total_pnl or 0) > 0]),
        "losing_operations": len([op for op in operations if (op.total_pnl or 0) < 0]),
        "breakeven_operations": len([op for op in operations if (op.total_pnl or 0) == 0])
    }
    
    return performance

@router.get("/labels")
async def get_labels_analysis(
    db: AsyncSession = Depends(get_db)
):
    """Get analysis by labels"""
    # Get all labels
    labels_result = await db.execute(Label.__table__.select())
    labels = labels_result.scalars().all()
    
    analysis = {}
    
    for label in labels:
        # Get operations for this label
        operations_result = await db.execute(
            Operation.__table__.select().where(Operation.label_id == label.id)
        )
        operations = operations_result.scalars().all()
        
        if operations:
            analysis[label.name] = {
                "total_operations": len(operations),
                "total_pnl": sum(op.total_pnl or 0 for op in operations),
                "average_pnl": sum(op.total_pnl or 0 for op in operations) / len(operations),
                "winning_operations": len([op for op in operations if (op.total_pnl or 0) > 0]),
                "losing_operations": len([op for op in operations if (op.total_pnl or 0) < 0])
            }
    
    return analysis