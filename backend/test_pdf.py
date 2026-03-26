import sys
import asyncio
sys.path.insert(0, 'c:/Users/Felipe/Documents/GitHub/trading-diary/backend')
from app.services.pdf_processor import PDFProcessor
from app.database import AsyncSessionLocal
from sqlalchemy import text
from app.models.operations import Operation
from app.models.transaction import Transaction
from app.models.brokerage_note import BrokerageNote
from app.models.import_logs import ImportLog
from app.models.labels import Label, OperationLabel
from app.models.transaction import Transaction
from app.models.brokerage_note import BrokerageNote

async def main():
    async with AsyncSessionLocal() as db:
        proc = PDFProcessor(db)
        with open(r'C:\Users\Felipe\Documents\GitHub\trading-diary\docs\pdf templates\nec_nota-corretagem_2026-03-05_equitiesoption_8656918_N29906415.pdf', 'rb') as f:
            pdf_bytes = f.read()
            
        try:
            log = await proc.process_pdf(pdf_bytes, 'test.pdf', 'admin')
            print('Log Object:', log.id)
        except Exception as e:
            import traceback
            traceback.print_exc()

        res = await db.execute(text("SELECT t.market, ot.option_type, ot.security FROM transactions t JOIN options_transactions ot ON t.id = ot.id"))
        print('Options transactions inserted:')
        for row in res.all():
            print(row)

asyncio.run(main())
