from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional

from ..database import get_db
from ..models.operations import Operation, OperationLeg
from ..models.labels import Label
from ..schemas.operations import OperationResponse, OperationLegResponse

router = APIRouter()

@router.get("/", response_model=List[OperationResponse])
async def get_operations(
    skip: int = 0, 
    limit: int = 100, 
    db: AsyncSession = Depends(get_db)
):
    """Get all operations with strategy and risk details"""
    stmt = select(Operation).offset(skip).limit(limit)
    result = await db.execute(stmt)
    operations = result.scalars().all()
    return operations

@router.get("/{operation_id:int}", response_model=OperationResponse)
async def get_operation(
    operation_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get specific operation by ID, including its legs"""
    stmt = select(Operation).where(Operation.id == operation_id)
    result = await db.execute(stmt)
    operation = result.scalar_one_or_none()
    
    if not operation:
        raise HTTPException(status_code=404, detail="Operation not found")
    return operation

@router.get("/{operation_id:int}/legs", response_model=List[OperationLegResponse])
async def get_operation_legs(
    operation_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get all legs for a specific operation"""
    stmt = select(OperationLeg).where(OperationLeg.operation_id == operation_id)
    result = await db.execute(stmt)
    legs = result.scalars().all()
    return legs
