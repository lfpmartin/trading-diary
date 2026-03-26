from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
import uuid
import hashlib
from datetime import datetime
import logging

from ..database import get_db
from ..models.import_logs import ImportLog, DocumentTypeEnum, ImportStatusEnum
from ..services.pdf_processor import PDFProcessor
from ..schemas.imports import ImportLogResponse, ImportStatusResponse

router = APIRouter()

logger = logging.getLogger(__name__)


def _build_import_log_response(import_log: ImportLog) -> ImportLogResponse:
    """Helper to build ImportLogResponse from an ImportLog ORM object."""
    return ImportLogResponse(
        id=import_log.id,
        filename=import_log.filename,
        upload_date=import_log.upload_date,
        document_type=import_log.document_type.value,
        status=import_log.status.value,
        processed_records=import_log.processed_records,
        errors=import_log.errors,
        uploaded_by=import_log.uploaded_by,
        account_id=import_log.account_id,
        trade_date=import_log.trade_date,
        note_number=import_log.note_number,
        broker_name=import_log.broker_name,
        final_balance=import_log.final_balance,
        balance_dc=import_log.balance_dc,
    )


@router.post("/upload", response_model=ImportLogResponse)
async def upload_pdf(
    file: UploadFile = File(...),
    password: Optional[str] = Form(None),
    uploaded_by: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db)
):
    """Upload a PDF file for processing"""

    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    # Read file content
    try:
        file_content = await file.read()
    except Exception as e:
        logger.error(f"Error reading file: {e}")
        raise HTTPException(
            status_code=500,
            detail="Error reading uploaded file"
        )

    # Generate file hash for deduplication
    file_hash = hashlib.sha256(file_content).hexdigest()

    # Check if file was already uploaded
    existing_import = await db.execute(
        select(ImportLog).where(ImportLog.raw_content_hash == file_hash)
    )
    existing_import = existing_import.scalar_one_or_none()

    if existing_import:
        raise HTTPException(
            status_code=400,
            detail={"message": "This file has already been uploaded", "id": existing_import.id}
        )

    # Create import log
    import_log = ImportLog(
        filename=file.filename,
        upload_date=datetime.utcnow(),
        document_type=DocumentTypeEnum.BMF,  # Will be updated after processing
        status=ImportStatusEnum.PENDING,
        raw_content_hash=file_hash,
        uploaded_by=uploaded_by or "anonymous",
    )

    db.add(import_log)
    await db.commit()
    await db.refresh(import_log)

    # Process PDF
    try:
        processor = PDFProcessor(db)
        document_type = await processor.detect_document_type(file_content)
        import_log.document_type = document_type
        import_log.status = ImportStatusEnum.PROCESSING
        await db.commit()

        # Process the PDF — the processor also backfills account_id, trade_date, etc.
        result = await processor.process_pdf(file_content, import_log.id, password=password)

        import_log.status = ImportStatusEnum.COMPLETED
        import_log.processed_records = result["processed_records"]
        import_log.errors = result.get("errors", [])
        await db.commit()
        await db.refresh(import_log)

        return _build_import_log_response(import_log)

    except Exception as e:
        logger.error(f"Error processing PDF: {e}")
        import_log.status = ImportStatusEnum.FAILED
        import_log.errors = [{"error": str(e)}]
        await db.commit()
        raise HTTPException(
            status_code=500,
            detail=f"Error processing PDF: {str(e)}"
        )


@router.get("/", response_model=List[ImportLogResponse])
async def list_imports(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """List all import logs"""
    result = await db.execute(
        select(ImportLog)
        .offset(skip)
        .limit(limit)
        .order_by(ImportLog.upload_date.desc())
    )
    imports = result.scalars().all()
    return [_build_import_log_response(log) for log in imports]


@router.get("/{import_id:int}", response_model=ImportLogResponse)
async def get_import(
    import_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get import log by ID"""
    result = await db.execute(
        select(ImportLog).where(ImportLog.id == import_id)
    )
    import_log = result.scalar_one_or_none()

    if not import_log:
        raise HTTPException(status_code=404, detail="Import not found")

    return _build_import_log_response(import_log)


@router.get("/{import_id:int}/status", response_model=ImportStatusResponse)
async def get_import_status(
    import_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get import processing status"""
    result = await db.execute(
        select(ImportLog).where(ImportLog.id == import_id)
    )
    import_log = result.scalar_one_or_none()

    if not import_log:
        raise HTTPException(status_code=404, detail="Import not found")

    return ImportStatusResponse(
        id=import_log.id,
        status=import_log.status.value,
        processed_records=import_log.processed_records,
        errors=import_log.errors,
        progress=100 if import_log.status == ImportStatusEnum.COMPLETED else 0
    )


@router.delete("/{import_id:int}")
async def delete_import(
    import_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete an import log and all related data."""
    # Find import log
    result = await db.execute(
        select(ImportLog).where(ImportLog.id == import_id)
    )
    import_log = result.scalar_one_or_none()

    if not import_log:
        raise HTTPException(status_code=404, detail="Import not found")

    # Deleting the ImportLog will also cascade delete all related operations (trades)
    await db.delete(import_log)
    await db.commit()

    return {"message": "Import and related data deleted successfully"}