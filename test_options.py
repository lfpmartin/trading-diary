import asyncio
import io
import fitz

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from backend.app.services.pdf_processor import PDFProcessor

async def main():
    with open(r"../docs/pdf templates/nec_nota-corretagem_2026-03-05_equitiesoption_8656918_N29906415.pdf", "rb") as f:
        file_content = f.read()

    # check pure text from fitz
    text = ""
    doc = fitz.open(stream=file_content, filetype="pdf")
    for i in range(len(doc)):
        text += doc[i].get_text("text") + "\n"
    
    print("----- FULL TEXT START -----")
    print(text)
    print("----- FULL TEXT END -----")

    # Let's see what the fallback parser would see
    lines = [line.strip() for line in text.split("\n")]
    new_transactions = []
    i = 0
    while i < len(lines):
        if lines[i] in ['C', 'V'] and i + 7 < len(lines):
            cv = lines[i]
            
            # Option format
            if "OPCAO" in lines[i+1].upper() or "OPÇÃO" in lines[i+1].upper():
                ticker = lines[i+3]
                qty_str = lines[i+4]
                price_str = lines[i+5]
                
                if qty_str.isdigit():
                    t_type = CorrePyTransactionType.BUY if cv == 'C' else CorrePyTransactionType.SELL
                    qty = Decimal(qty_str)
                    price = Decimal(price_str.replace('.', '').replace(',', '.'))
                    
                    cp_trans = CorrePyTransaction(
                        transaction_type=t_type,
                        amount=qty,
                        unit_price=price,
                        security=Security(name=ticker)
                    )
                    new_transactions.append(cp_trans)
                    # print(f"Found Option {cv} at {i}: {ticker} {qty_str} {price_str}")
                    i += 8
                    continue
                    
            # Spot/BMF format
            else:
                ticker = lines[i+1]
                date_str = lines[i+2]
                qty_str = lines[i+3]
                price_str = lines[i+4]
                
                if re.match(r'^\d{2}/\d{2}/\d{4}$', date_str) and qty_str.isdigit():
                    t_type = CorrePyTransactionType.BUY if cv == 'C' else CorrePyTransactionType.SELL
                    qty = Decimal(qty_str)
                    price = Decimal(price_str.replace('.', '').replace(',', '.'))
                    
                    cp_trans = CorrePyTransaction(
                        transaction_type=t_type,
                        amount=qty,
                        unit_price=price,
                        security=Security(name=ticker)
                    )
                    new_transactions.append(cp_trans)
                    i += 9
                    continue
        i += 1
    
    print(f"Extracted {len(new_transactions)} transactions")
    for t in new_transactions:
        print(t)


if __name__ == "__main__":
    asyncio.run(main())
