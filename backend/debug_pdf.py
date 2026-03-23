
import io
import sys
from decimal import Decimal
from correpy.parsers.brokerage_notes.parser_factory import ParserFactory

def debug_pdf(pdf_path):
    with open(pdf_path, 'rb') as f:
        pdf_content = f.read()
    
    pdf_stream = io.BytesIO(pdf_content)
    parser_factory = ParserFactory(pdf_stream)
    correpy_notes = parser_factory.parse()
    
    for i, note in enumerate(correpy_notes):
        print(f"\nNote {i+1} attributes: {dir(note)}")
        
        for t in note.transactions:
            print(f"  Transaction Type: {t.transaction_type}")
            print(f"  Transaction Type Name: {t.transaction_type.name}")
            print(f"  Transaction Type Value: {t.transaction_type.value}")
            print(f"  Security Name: {t.security.name}")
            print(f"  Security Attributes: {dir(t.security)}")
            # Check all attributes of CP transaction
            print(f"  All attributes: {dir(t)}")
            # Try to see if there is any 'market' or 'type' related field
            for attr in ['market_type', 'market', 'trade_type', 'type', 'debit_credit', 'side', 'operation']:
                if hasattr(t, attr):
                    print(f"  {attr}: {getattr(t, attr)}")

if __name__ == "__main__":
    pdf_file = r"c:\Users\Felipe\Documents\GitHub\trading-diary\docs\pdf templates\nec_nota-corretagem_2026-03-05_equitiesoption_8656918_N29906415.pdf"
    debug_pdf(pdf_file)
