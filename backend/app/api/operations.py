from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from ..database import get_db
from ..models.operations import Operation, OperationLeg
from ..models.labels import Label

router = APIRouter()

@router.get("/")
async def get_operations(
    skip: int = 0, 
    limit: int = 100, 
    db: AsyncSession = Depends(get_db)
):
    """Get all operations"""
    result = await db.execute(
        Operation.__table__.select().offset(skip).limit(limit)
    )
    operations = result.scalars().all()
    return operations

@router.get("/{operation_id}")
async def get_operation(
    operation_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get specific operation by ID"""
    result = await db.execute(
        Operation.__table__.select().where(Operation.id == operation_id)
    )
    operation = result.scalar()
    if not operation:
        raise HTTPException(status_code=404, detail="Operation not found")
    return operation

@router.get("/{operation_id}/legs")
async def get_operation_legs(
    operation_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get all legs for a specific operation"""
    result = await db.execute(
        OperationLeg.__table__.select().where(OperationLeg.operation_id == operation_id)
    )
    legs = result.scalars().all()
    return legs

@router.get("/by-label/{label_id}")
async def get_operations_by_label(
    label_id: int,
    skip: int = 0, 
    limit: int = 100, 
    db: AsyncSession = Depends(get_db)
):
    """Get operations by label"""
    result = await db.execute(
        Operation.__table__.select().where(Operation.label_id == label_id).offset(skip).limit(limit)
    )
    operations = result.scalars().all()
    return operations
