import asyncio
from app.api.imports import upload_pdf
from app.database import AsyncSessionLocal
from fastapi import UploadFile
import io
import uuid

async def test():
    with open('../docs/pdf templates/nec_nota-corretagem_2026-03-05_spot_8656918_N29906416.pdf', 'rb') as f:
        file_content = f.read()
    
    # We need to mock the read() method slightly because Starlette's UploadFile uses spooled files
    class MockUploadFile:
        def __init__(self, filename, content):
            self.filename = filename
            self._content = content
        async def read(self):
            return self._content

    upload_file = MockUploadFile(filename=f"test_{uuid.uuid4().hex}.pdf", content=file_content)
    
    async with AsyncSessionLocal() as db:
        try:
            result = await upload_pdf(file=upload_file, password=None, uploaded_by="test", db=db)
            print("Success!", result)
        except Exception as e:
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test())
