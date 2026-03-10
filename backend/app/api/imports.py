from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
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

@router.post("/upload", response_model=ImportLogResponse)
async def upload_pdf(
    file: UploadFile = File(...),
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
        db.select(ImportLog).where(ImportLog.raw_content_hash == file_hash)
    )
    existing_import = existing_import.scalar_one_or_none()
    
    if existing_import:
        raise HTTPException(
            status_code=400,
            detail="This file has already been uploaded"
        )
    
    # Create import log
    import_log = ImportLog(
        filename=file.filename,
        upload_date=datetime.utcnow(),
        document_type=DocumentTypeEnum.BMF,  # Will be updated after processing
        status=ImportStatusEnum.PENDING,
        raw_content_hash=file_hash
    )
    
    db.add(import_log)
    await db.commit()
    await db.refresh(import_log)
    
    # Process PDF in background (for now, process synchronously)
    try:
        processor = PDFProcessor(db)
        document_type = await processor.detect_document_type(file_content)
        import_log.document_type = document_type
        import_log.status = ImportStatusEnum.PROCESSING
        await db.commit()
        
        # Process the PDF
        result = await processor.process_pdf(file_content, import_log.id)
        
        import_log.status = ImportStatusEnum.COMPLETED
        import_log.processed_records = result.processed_records
        import_log.errors = result.errors
        await db.commit()
        
        return ImportLogResponse(
            id=import_log.id,
            filename=import_log.filename,
            upload_date=import_log.upload_date,
            document_type=import_log.document_type.value,
            status=import_log.status.value,
            processed_records=import_log.processed_records,
            errors=import_log.errors
        )
        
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
        db.select(ImportLog)
        .offset(skip)
        .limit(limit)
        .order_by(ImportLog.upload_date.desc())
    )
    imports = result.scalars().all()
    
    return [
        ImportLogResponse(
            id=import_log.id,
            filename=import_log.filename,
            upload_date=import_log.upload_date,
            document_type=import_log.document_type.value,
            status=import_log.status.value,
            processed_records=import_log.processed_records,
            errors=import_log.errors
        )
        for import_log in imports
    ]

@router.get("/{import_id}", response_model=ImportLogResponse)
async def get_import(
    import_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get import log by ID"""
    result = await db.execute(
        db.select(ImportLog).where(ImportLog.id == import_id)
    )
    import_log = result.scalar_one_or_none()
    
    if not import_log:
        raise HTTPException(status_code=404, detail="Import not found")
    
    return ImportLogResponse(
        id=import_log.id,
        filename=import_log.filename,
        upload_date=import_log.upload_date,
        document_type=import_log.document_type.value,
        status=import_log.status.value,
        processed_records=import_log.processed_records,
        errors=import_log.errors
    )

@router.get("/{import_id}/status", response_model=ImportStatusResponse)
async def get_import_status(
    import_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get import status"""
    result = await db.execute(
        db.select(ImportLog).where(ImportLog.id == import_id)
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