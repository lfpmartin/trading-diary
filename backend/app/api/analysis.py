from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from sqlalchemy import func, and_, or_, select
from ..database import get_db
from ..models.transaction import Transaction, TransactionType
from ..models.brokerage_note import BrokerageNote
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
    stmt = (
        select(Transaction, BrokerageNote)
        .join(BrokerageNote, Transaction.brokerage_note_id == BrokerageNote.id)
    )
    
    if start_date:
        stmt = stmt.where(BrokerageNote.reference_date >= start_date)
    if end_date:
        stmt = stmt.where(BrokerageNote.reference_date <= end_date)
        
    result = await db.execute(stmt)
    rows = result.all()
    
    # Calculate daily volume (P&L requires average price logic not yet implemented)
    daily_volume = {}
    
    for trans, note in rows:
        tr_date = note.reference_date.isoformat()
        if tr_date not in daily_volume:
            daily_volume[tr_date] = 0
        daily_volume[tr_date] += float(trans.amount * trans.unit_price)
    
    return {"daily_volume": daily_volume}

@router.get("/monthly")
async def get_monthly_pnl(
    year: Optional[int] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get monthly P&L analysis"""
    current_year = datetime.now().year
    target_year = year or current_year
    
    stmt = (
        select(Transaction, BrokerageNote)
        .join(BrokerageNote, Transaction.brokerage_note_id == BrokerageNote.id)
    )
    
    result = await db.execute(stmt)
    rows = result.all()
    
    # Calculate monthly volume
    monthly_volume = {i: 0 for i in range(1, 13)}
    
    for trans, note in rows:
        if note.reference_date.year == target_year:
            month = note.reference_date.month
            monthly_volume[month] += float(trans.amount * trans.unit_price)
    
    return {"year": target_year, "monthly_volume": monthly_volume}

@router.get("/operations")
async def get_operations_performance(
    db: AsyncSession = Depends(get_db)
):
    """Get operations performance analysis"""
    # Using existing Operation model
    stmt = select(Operation)
    result = await db.execute(stmt)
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
    labels_stmt = select(Label)
    labels_result = await db.execute(labels_stmt)
    labels = labels_result.scalars().all()
    
    analysis = {}
    
    for label in labels:
        # Get operations for this label (assuming label field in Operation or many-to-many)
        # The previous code used label_id which I didn't see in the Operation model I viewed.
        # Let's check Operation model again. 
        # Ah, I see "label = Column(String(100))" in Operation.
        
        ops_stmt = select(Operation).where(Operation.label == label.name)
        operations_result = await db.execute(ops_stmt)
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