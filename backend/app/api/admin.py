from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from ..database import get_db, Base
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.delete("/clear-database")
async def clear_database(db: AsyncSession = Depends(get_db)):
    """
    DANGER: This endpoint deletes all data from all tables in the database.
    Use only for testing purposes.
    """
    try:
        # Get all table names from metadata
        # We need to delete in order to respect foreign key constraints if they exist
        # and are enforced. In SQLite, we can also temporarily disable foreign keys.
        
        await db.execute(text("PRAGMA foreign_keys = OFF"))
        
        # We'll iterate through all tables in Base.metadata
        for table in reversed(Base.metadata.sorted_tables):
            await db.execute(text(f"DELETE FROM {table.name}"))
        
        await db.execute(text("PRAGMA foreign_keys = ON"))
        await db.commit()
        
        return {"message": "All data cleared successfully"}
    except Exception as e:
        await db.rollback()
        logger.error(f"Error clearing database: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to clear database: {str(e)}")
