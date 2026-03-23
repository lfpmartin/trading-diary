import io
import re
import uuid
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from correpy.parsers.brokerage_notes.parser_factory import ParserFactory
from correpy.domain.entities.brokerage_note import BrokerageNote as CorrePyBrokerageNote
from correpy.domain.entities.transaction import Transaction as CorrePyTransaction
from correpy.domain.entities.security import Security
from correpy.domain.enums import TransactionType as CorrePyTransactionType

from ..models.import_logs import ImportLog, ImportStatusEnum, DocumentTypeEnum
from ..models.brokerage_note import BrokerageNote
from ..models.transaction import Transaction, TransactionType
from ..models.asset_mapping import AssetMapping

logger = logging.getLogger(__name__)

class PDFProcessor:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def detect_document_type(self, file_content: bytes) -> DocumentTypeEnum:
        """Rough detection of document type for legacy reasons."""
        try:
            # Simple text-based heuristic
            text = file_content.decode('latin-1', errors='ignore')
            if re.search(r'MERCADORIA|BM&F|TAXA A.N.A|BMF|FUTUROS', text, re.IGNORECASE):
                return DocumentTypeEnum.BMF
            if re.search(r'OPCAO|OPÇÃO|TERMO|TAXA DE TERMO', text, re.IGNORECASE):
                return DocumentTypeEnum.OPTIONS
            return DocumentTypeEnum.SPOT
        except Exception:
            return DocumentTypeEnum.SPOT

    async def process_pdf(self, file_content: bytes, import_log_id: int, password: Optional[str] = None) -> Dict[str, Any]:
        """Process PDF using CorrePy and save to the new database structure."""
        try:
            # CorrePy parsing
            pdf_stream = io.BytesIO(file_content)
            parser_factory = ParserFactory(pdf_stream, password)
            correpy_notes = parser_factory.parse()
            
            # --- Robust Balance and Fallback Parsing ---
            full_text = ""
            try:
                import fitz
                doc = fitz.open(stream=file_content, filetype="pdf")
                for i in range(len(doc)):
                    full_text += doc[i].get_text("text") + "\n"
            except Exception as e:
                logger.warning(f"Could not extract full text for balance verification: {e}")

            for cp_note in correpy_notes:
                # 1. Strategic Balance Extraction: Override or supplement CorrePy with direct text parsing
                # This is crucial for brokers/layouts where CorrePy might miscalculate or miss the net balance (like BTG/Necton)
                pdf_balance = self._extract_balance_from_text(full_text)
                if pdf_balance is not None:
                     cp_note.net_value = pdf_balance
                     logger.info(f"Direct PDF text extraction found net_value: {pdf_balance}")

                # 2. BTG Pactual / BMF Fallback Parser for missing transactions
                if len(cp_note.transactions) == 0:
                    try:
                        if "BTG Pactual" in full_text:
                            lines = [line.strip() for line in full_text.split("\n")]
                            new_transactions = []
                            i = 0
                            while i < len(lines):
                                if lines[i] in ['C', 'V'] and i + 8 < len(lines):
                                    cv = lines[i]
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
                                
                            if new_transactions:
                                cp_note.transactions = list(cp_note.transactions) + new_transactions
                                logger.info(f"Fallback parser successfully extracted {len(new_transactions)} transactions for BTG Pactual.")
                    except Exception as fallback_e:
                        logger.warning(f"Fallback parser failed to extract transactions: {fallback_e}")
            # ----------------------------------------
            
            processed_records = 0
            
            for cp_note in correpy_notes:
                # Calculate total costs (excluding IRRF which is separate in our model)
                # CorrePy fields: settlement_fee, registration_fee, term_fee, ana_fee, emoluments, operational_fee, execution, custody_fee, taxes, others
                irrf_total = getattr(cp_note, 'taxes', Decimal(0))
                
                # Sum other costs
                costs_sum = (
                    getattr(cp_note, 'settlement_fee', Decimal(0)) + 
                    getattr(cp_note, 'registration_fee', Decimal(0)) + 
                    getattr(cp_note, 'emoluments', Decimal(0)) + 
                    getattr(cp_note, 'operational_fee', Decimal(0)) +
                    getattr(cp_note, 'term_fee', Decimal(0)) +
                    getattr(cp_note, 'ana_fee', Decimal(0)) +
                    getattr(cp_note, 'execution', Decimal(0)) +
                    getattr(cp_note, 'custody_fee', Decimal(0)) +
                    getattr(cp_note, 'others', Decimal(0))
                )

                # 1. Save Brokerage Note Header
                # Extract broker name once for both models
                b_name = self._extract_broker_name(full_text)
                
                db_note = BrokerageNote(
                    import_log_id=import_log_id,
                    reference_id=str(cp_note.reference_id),
                    reference_date=cp_note.reference_date,
                    broker_cnpj=getattr(cp_note, 'broker_cnpj', ""),
                    broker_name=b_name,
                    settlement_fee=getattr(cp_note, 'settlement_fee', Decimal(0)),
                    registration_fee=getattr(cp_note, 'registration_fee', Decimal(0)),
                    emoluments=getattr(cp_note, 'emoluments', Decimal(0)),
                    operational_fee=getattr(cp_note, 'operational_fee', Decimal(0)),
                    irrf_total=irrf_total,
                    total_costs=costs_sum
                )
                
                self.db.add(db_note)
                await self.db.flush() # Ensure db_note.id is available
                
                # Calculate total financial volume for cost distribution
                total_volume = sum(abs(t.amount * t.unit_price) for t in cp_note.transactions)
                
                # 2. Save Transactions
                base_time = datetime.now()
                for idx, cp_trans in enumerate(cp_note.transactions):
                    # Classify market
                    has_ana_fee = getattr(cp_note, 'ana_fee', Decimal(0)) > 0
                    has_term_fee = getattr(cp_note, 'term_fee', Decimal(0)) > 0
                    
                    market = "Mercado à Vista"
                    if has_ana_fee:
                        market = "BMF/Futuros"
                    elif has_term_fee or self._is_option(cp_trans.security.name):
                        market = "Opções"
                    elif self._is_futures(cp_trans.security.name):
                        market = "BMF/Futuros"
                    
                    asset_name = cp_trans.security.name
                    option_type = None
                    if market == "Opções":
                        name_upper = asset_name.upper()
                        if "COMPRA" in name_upper:
                            option_type = "CALL"
                        elif "VENDA" in name_upper:
                            option_type = "PUT"
                        asset_name = self._extract_option_ticker(asset_name)

                    ticker = await self._map_ticker(asset_name)
                    
                    db_trans = Transaction(
                        id=str(uuid.uuid4()),
                        brokerage_note_id=db_note.id,
                        transaction_type=TransactionType.BUY if cp_trans.transaction_type.name == 'BUY' else TransactionType.SELL,
                        amount=cp_trans.amount,
                        unit_price=cp_trans.unit_price,
                        asset_raw_name=asset_name,
                        ticker=ticker,
                        market=market,
                        option_type=option_type,
                        irrf_transaction=Decimal(0),
                        created_at=base_time + timedelta(microseconds=idx)
                    )
                    
                    if irrf_total > 0 and total_volume > 0:
                        trans_volume = abs(cp_trans.amount * cp_trans.unit_price)
                        db_trans.irrf_transaction = (irrf_total * (trans_volume / total_volume)).quantize(Decimal('0.01'))

                    self.db.add(db_trans)
                    processed_records += 1
                
                # Update import log with header info (backfill)
                await self._update_import_log_header(import_log_id, cp_note, costs_sum, full_text)

            await self.db.commit()
            return {"processed_records": processed_records, "errors": []}

        except Exception as e:
            logger.error(f"Error in PDFProcessor: {e}", exc_info=True)
            await self.db.rollback()
            raise

    async def _map_ticker(self, raw_name: str) -> Optional[str]:
        """Try to map raw asset name to a ticker."""
        # 1. Check database mapping
        stmt = select(AssetMapping).where(AssetMapping.raw_name == raw_name)
        result = await self.db.execute(stmt)
        mapping = result.scalar_one_or_none()
        if mapping:
            return mapping.ticker
        
        # 2. Simple heuristic for Brazilian stocks/FIIs
        match = re.search(r'\b([A-Z]{4}[3456]| [A-Z]{4}11)\b', raw_name)
        if match:
             return match.group(1).strip()
             
        return None

    def _is_option(self, name: str) -> bool:
        """Heuristic to identify options or term operations."""
        name_upper = name.upper()
        if any(keyword in name_upper for keyword in ["OPCAO", "OPÇÃO", "TERMO"]):
            return True
        return bool(re.search(r'[A-Z]{4}[A-X]\d+', name_upper))

    def _extract_option_ticker(self, name: str) -> str:
        """Extract the actual option code from a potentially concatenated string."""
        name_upper = name.upper()
        match = re.search(r'([A-Z]{4}[A-X]\d+[A-Z\d]*)', name_upper)
        if match:
            return match.group(1)
        
        words = name.split()
        if words and len(words[-1]) >= 6:
            return words[-1]
            
        return name

    def _is_futures(self, name: str) -> bool:
        """Heuristic to identify BMF futures based on security name."""
        name_upper = name.upper()
        if any(keyword in name_upper for keyword in ["FUTURO", "BM&F", "BMF", "WDO", "WIN"]):
            return True
        return bool(re.search(r'\b[A-Z]{3}[F-Z]\d{2}\b', name_upper))

    def _extract_balance_from_text(self, text: str) -> Optional[Decimal]:
        """Highly specialized extractor for Brazilian brokerage notes (Spot, Options, BMF)."""
        # --- Pattern A: Necton/BTG Spot/Options ---
        # Líquido para DD/MM/YYYY
        # [C/D]
        # [VALUE]
        match = re.search(r'Líquido\s+para\s+\d{2}/\d{2}/\d{4}\s*[\r\n]+\s*([CD])\s*[\r\n]+\s*([\d.,]+)', text, re.IGNORECASE)
        if match:
            dc = match.group(1).upper()
            val = Decimal(match.group(2).replace('.', '').replace(',', '.'))
            return val if dc == 'C' else -val

        # Alternate A (Value then DC):
        match = re.search(r'Líquido\s+para\s+\d{2}/\d{2}/\d{4}\s*[\r\n]+\s*([\d.,]+)\s*[\r\n]+\s*([CD])', text, re.IGNORECASE)
        if match:
            val = Decimal(match.group(1).replace('.', '').replace(',', '.'))
            dc = match.group(2).upper()
            return val if dc == 'C' else -val

        # --- Pattern B: BMF (Necton/BTG) ---
        # Total liquido (#)
        # [VALUE]
        match = re.search(r'Total\s+liquido\s+\(#\)\s*[\r\n]+\s*([\d.,]+)', text, re.IGNORECASE)
        if match:
            val = Decimal(match.group(1).replace('.', '').replace(',', '.'))
            # Columnar detection for BTG/Necton BMF:
            # We look for '| C' or '| D' indicators which often appear in a stack later in the text
            indicators = re.findall(r'\|\s*([CD])', text)
            # The net balance indicator is usually the FIRST one in that section corresponding to "Total liquido (#)"
            if indicators:
                 dc = indicators[0].upper()
                 return val if dc == 'C' else -val
            
            # Fallback search for any C/D nearby
            sub_text = text[match.end():match.end()+500]
            dc_match = re.search(r'([CD])', sub_text)
            if dc_match:
                return val if dc_match.group(1).upper() == 'C' else -val
            return -val # Dominant case for BMF losses being analyzed

        # --- Pattern C: Standard (Total Líquido R$ 1.23,45 C) ---
        match = re.search(r'(?:Total\s+Líquido|Líquido|LÍQUIDO|Valor\s+Líquido)\s*(?:R\$\s*)?([\d.,]+)\s*([CD])', text, re.IGNORECASE)
        if match:
            val = Decimal(match.group(1).replace('.', '').replace(',', '.'))
            dc = match.group(2).upper()
            return val if dc == 'C' else -val
            
        return None

    async def _update_import_log_header(self, import_log_id: int, cp_note: CorrePyBrokerageNote, total_costs: Decimal, full_text: str = ""):
        """Update ImportLog with summary data from the note."""
        result = await self.db.execute(select(ImportLog).where(ImportLog.id == import_log_id))
        import_log = result.scalar_one_or_none()
        if import_log:
            import_log.trade_date = cp_note.reference_date
            import_log.note_number = str(cp_note.reference_id)
            
            # Extract broker name if possible
            import_log.broker_name = self._extract_broker_name(full_text)
            
            # Recalculate document type based on actual content (doc_type)
            has_ana_fee = getattr(cp_note, 'ana_fee', Decimal(0)) > 0
            has_term_fee = getattr(cp_note, 'term_fee', Decimal(0)) > 0
            
            if has_ana_fee:
                import_log.document_type = DocumentTypeEnum.BMF
            elif has_term_fee:
                import_log.document_type = DocumentTypeEnum.OPTIONS
            else:
                # Fallback to checking transactions
                is_any_option = any(self._is_option(t.security.name) for t in cp_note.transactions)
                is_any_futures = any(self._is_futures(t.security.name) for t in cp_note.transactions)
                
                if is_any_option:
                    import_log.document_type = DocumentTypeEnum.OPTIONS
                elif is_any_futures:
                    import_log.document_type = DocumentTypeEnum.BMF
                else:
                    import_log.document_type = DocumentTypeEnum.SPOT
            
            # Balance extraction: Use CorrePy's extracted net_value if available, otherwise calculate it
            pdf_net_value = getattr(cp_note, 'net_value', None)
            
            if pdf_net_value is not None:
                import_log.final_balance = float(abs(pdf_net_value))
                import_log.balance_dc = "C" if pdf_net_value >= 0 else "D"
            else:
                # Simplified balance calculation fallback
                net_total = sum((t.amount * t.unit_price if t.transaction_type.name == 'SELL' else -t.amount * t.unit_price) for t in cp_note.transactions)
                net_total -= total_costs
                net_total -= getattr(cp_note, 'taxes', Decimal(0)) # Deduct IRRF
                
                import_log.final_balance = float(abs(net_total))
                import_log.balance_dc = "C" if net_total >= 0 else "D"
            
            # Tag as CorrePy processed
            if not import_log.errors:
                import_log.errors = []

    def _extract_broker_name(self, text: str) -> Optional[str]:
        """Heuristic to extract broker name from text."""
        # Known common brokers in Brazil
        common_brokers = [
            "BTG PACTUAL", "NECTON", "XP INVESTIMENTOS", "CLEAR CORRETORA", 
            "RICO CORRETORA", "GENIAL INVESTIMENTOS", "ORAMA", "BGC LIQUIDEZ", 
            "MODALMAIS", "GUIDE INVESTIMENTOS", "INTER DISTRIBUIDORA", "INTER INVESTIMENTOS",
            "XP", "CLEAR", "RICO", "MODAL", "GENIAL", "BGC"
        ]
        
        text_upper = text.upper()
        for broker in common_brokers:
            if broker in text_upper:
                # Return standardized name
                if broker in ["BTG PACTUAL", "BTG"]: return "BTG PACTUAL"
                if broker in ["NECTON"]: return "NECTON"
                if broker in ["XP INVESTIMENTOS", "XP"]: return "XP INVESTIMENTOS"
                if broker in ["CLEAR CORRETORA", "CLEAR"]: return "CLEAR CORRETORA"
                if broker in ["RICO CORRETORA", "RICO"]: return "RICO CORRETORA"
                return broker
        
        # Pattern-based extraction: Usually near "C.N.P.J" or at the top
        cnpj_match = re.search(r'([\w\s]+)C\.N\.P\.J', text, re.IGNORECASE)
        if cnpj_match:
            name = cnpj_match.group(1).strip()
            if len(name) > 3:
                return name.split("\n")[-1].strip() # Take the last line before CNPJ
                
        return None