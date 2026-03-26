import asyncio
from datetime import datetime
from app.database import AsyncSessionLocal
from app.services.pdf_processor import PDFProcessor
from app.models.import_logs import ImportLog, DocumentTypeEnum, ImportStatusEnum
import uuid

async def test():
    with open('../docs/pdf templates/nec_nota-corretagem_2026-03-05_spot_8656918_N29906416.pdf', 'rb') as f:
        file_content = f.read()

    async with AsyncSessionLocal() as db:
        try:
            # Create import log
            import_log = ImportLog(
                filename="test.pdf",
                upload_date=datetime.utcnow(),
                document_type=DocumentTypeEnum.SPOT,
                status=ImportStatusEnum.PENDING,
                raw_content_hash=uuid.uuid4().hex,
                uploaded_by="anonymous",
            )
            db.add(import_log)
            await db.commit()
            await db.refresh(import_log)
            print("ImportLog saved with ID:", import_log.id)

            processor = PDFProcessor(db)
            result = await processor.process_pdf(file_content, import_log.id)
            print("Success!", result)
        except Exception as e:
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test())
