import pdfplumber
import re
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..models.import_logs import ImportLog, DocumentTypeEnum
from ..models.bmf_trades import BmfTradeHeader, BmfTrade, BmfTradeFooter
from ..models.options_trades import OptionsTradeHeader, OptionsTrade, OptionsTradeFooter
from ..models.spot_trades import SpotTradeHeader, SpotTrade, SpotTradeFooter
from ..models.raw_pdf_data import RawPdfData

logger = logging.getLogger(__name__)

class PDFProcessor:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def detect_document_type(self, file_content: bytes) -> DocumentTypeEnum:
        """Detect document type based on PDF content"""
        try:
            with pdfplumber.open(file_content) as pdf:
                first_page = pdf.pages[0]
                text = first_page.extract_text()
                
                # Look for document type indicators
                if re.search(r'VWDOJ\d+|CWINJ\d+|VWINJ\d+', text):
                    return DocumentTypeEnum.BMF
                elif re.search(r'BOVAC\d+|BOVAO\d+|LFTB\d+', text):
                    return DocumentTypeEnum.OPTIONS
                elif re.search(r'LFTB\d+|ITUB\d+|VALE\d+', text):
                    return DocumentTypeEnum.SPOT
                else:
                    # Default to BMF if unsure, as it's the most common
                    return DocumentTypeEnum.BMF
                    
        except Exception as e:
            logger.error(f"Error detecting document type: {e}")
            return DocumentTypeEnum.BMF
    
    async def process_pdf(self, file_content: bytes, import_log_id: int) -> Dict[str, Any]:
        """Process PDF and extract data"""
        try:
            with pdfplumber.open(file_content) as pdf:
                # Extract all text for analysis
                full_text = ""
                for page in pdf.pages:
                    full_text += page.extract_text() + "\n"
                
                # Detect document type
                document_type = await self.detect_document_type(file_content)
                
                if document_type == DocumentTypeEnum.BMF:
                    result = await self._process_bmf_pdf(pdf, import_log_id)
                elif document_type == DocumentTypeEnum.OPTIONS:
                    result = await self._process_options_pdf(pdf, import_log_id)
                elif document_type == DocumentTypeEnum.SPOT:
                    result = await self._process_spot_pdf(pdf, import_log_id)
                else:
                    raise ValueError(f"Unknown document type: {document_type}")
                
                # Save raw PDF data for debugging
                await self._save_raw_pdf_data(full_text, import_log_id)
                
                return result
                
        except Exception as e:
            logger.error(f"Error processing PDF: {e}")
            raise
    
    async def _process_bmf_pdf(self, pdf, import_log_id: int) -> Dict[str, Any]:
        """Process BMF/Futures PDF"""
        processed_records = 0
        errors = []
        
        try:
            # Extract header information
            header = await self._extract_bmf_header(pdf, import_log_id)
            
            # Extract trades
            trades = await self._extract_bmf_trades(pdf, import_log_id, header.id)
            processed_records += len(trades)
            
            # Extract footer
            footer = await self._extract_bmf_footer(pdf, import_log_id, header.id)
            
            return {
                "processed_records": processed_records,
                "errors": errors
            }
            
        except Exception as e:
            errors.append({"error": f"BMF processing error: {str(e)}"})
            return {
                "processed_records": processed_records,
                "errors": errors
            }
    
    async def _process_options_pdf(self, pdf, import_log_id: int) -> Dict[str, Any]:
        """Process Options PDF"""
        processed_records = 0
        errors = []
        
        try:
            # Extract header information
            header = await self._extract_options_header(pdf, import_log_id)
            
            # Extract trades
            trades = await self._extract_options_trades(pdf, import_log_id, header.id)
            processed_records += len(trades)
            
            # Extract footer
            footer = await self._extract_options_footer(pdf, import_log_id, header.id)
            
            return {
                "processed_records": processed_records,
                "errors": errors
            }
            
        except Exception as e:
            errors.append({"error": f"Options processing error: {str(e)}"})
            return {
                "processed_records": processed_records,
                "errors": errors
            }
    
    async def _process_spot_pdf(self, pdf, import_log_id: int) -> Dict[str, Any]:
        """Process SPOT/Stocks PDF"""
        processed_records = 0
        errors = []
        
        try:
            # Extract header information
            header = await self._extract_spot_header(pdf, import_log_id)
            
            # Extract trades
            trades = await self._extract_spot_trades(pdf, import_log_id, header.id)
            processed_records += len(trades)
            
            # Extract footer
            footer = await self._extract_spot_footer(pdf, import_log_id, header.id)
            
            return {
                "processed_records": processed_records,
                "errors": errors
            }
            
        except Exception as e:
            errors.append({"error": f"SPOT processing error: {str(e)}"})
            return {
                "processed_records": processed_records,
                "errors": errors
            }
    
    async def _extract_bmf_header(self, pdf, import_log_id: int) -> BmfTradeHeader:
        """Extract BMF header information"""
        first_page = pdf.pages[0]
        text = first_page.extract_text()
        
        # Extract broker information
        broker_name = self._extract_field(text, r'Corretora\s*([\w\s]+)')
        broker_cnpj = self._extract_field(text, r'C.N.P.J\.\s*([\d\.\-]+)')
        
        # Extract client information
        client_name = self._extract_field(text, r'Cliente\s*([\w\s]+)')
        client_cpf_cnpj = self._extract_field(text, r'C.N.P.J/C.P.F\s*([\d\.\-]+)')
        
        # Extract note information
        note_number = self._extract_field(text, r'Nr\. nota\s*(\d+)')
        note_date = self._extract_field(text, r'Data pregão\s*([\d/]+)')
        
        header = BmfTradeHeader(
            import_log_id=import_log_id,
            broker_name=broker_name,
            broker_cnpj=broker_cnpj,
            client_name=client_name,
            client_cpf_cnpj=client_cpf_cnpj,
            note_number=note_number,
            note_date=datetime.strptime(note_date, '%d/%m/%Y') if note_date else None
        )
        
        self.db.add(header)
        await self.db.commit()
        await self.db.refresh(header)
        
        return header
    
    async def _extract_bmf_trades(self, pdf, import_log_id: int, header_id: int) -> List[BmfTrade]:
        """Extract BMF trades from PDF"""
        trades = []
        
        for page_num, page in enumerate(pdf.pages):
            text = page.extract_text()
            
            # Look for trade rows using regex
            # Pattern: Buy/Sell | Mercadoria | Vencimento | Quantidade | Preço | Tipo | Valor | D/C | Taxa
            trade_pattern = r'([CV])\s+([A-Z0-9]+)\s+([\d/]+)\s+([\d\.]+)\s+([\d\.,]+)\s+(DAY TRADE)\s+([\d\.,]+)\s+([DC])\s+([\d\.,]+)'
            
            matches = re.findall(trade_pattern, text)
            
            for match in matches:
                buy_sell, mercadoria, vencimento, quantidade, preco_ajuste, tipo_negocio, valor_operacao, debito_credito, taxa_operacional = match
                
                trade = BmfTrade(
                    import_log_id=import_log_id,
                    header_id=header_id,
                    buy_sell=buy_sell,
                    mercadoria=mercadoria,
                    vencimento=vencimento,
                    quantidade=float(quantidade.replace('.', '').replace(',', '.')),
                    preco_ajuste=float(preco_ajuste.replace('.', '').replace(',', '.')),
                    tipo_negocio=tipo_negocio,
                    valor_operacao=float(valor_operacao.replace('.', '').replace(',', '.')),
                    debito_credito=debito_credito,
                    taxa_operacional=float(taxa_operacional.replace('.', '').replace(',', '.'))
                )
                
                trades.append(trade)
                self.db.add(trade)
        
        await self.db.commit()
        return trades
    
    async def _extract_bmf_footer(self, pdf, import_log_id: int, header_id: int) -> BmfTradeFooter:
        """Extract BMF footer summary information"""
        last_page = pdf.pages[-1]
        text = last_page.extract_text()
        
        # Extract footer values using regex patterns
        footer_data = {}
        
        # Extract various footer fields
        fields = {
            'total_liquido': r'Total líquido da nota\s*([\d\.,]+)',
            'taxa_operacional': r'Taxa operacional\s*([\d\.,]+)',
            'emolumentos': r'Emolumentos\s*([\d\.,]+)',
        }
        
        for field_name, pattern in fields.items():
            value = self._extract_field(text, pattern)
            if value:
                footer_data[field_name] = float(value.replace('.', '').replace(',', '.'))
        
        footer = BmfTradeFooter(
            header_id=header_id,
            **footer_data
        )
        
        self.db.add(footer)
        await self.db.commit()
        await self.db.refresh(footer)
        
        return footer
    
    def _extract_field(self, text: str, pattern: str) -> Optional[str]:
        """Extract a field value using regex pattern"""
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return None
    
    async def _save_raw_pdf_data(self, full_text: str, import_log_id: int):
        """Save raw PDF text for debugging and audit purposes"""
        # Split text into lines and save each as a raw data field
        lines = full_text.split('\n')
        
        for line_num, line in enumerate(lines):
            if line.strip():  # Only save non-empty lines
                raw_data = RawPdfData(
                    import_log_id=import_log_id,
                    field_name=f"line_{line_num + 1}",
                    field_value=line.strip(),
                    field_type="text",
                    extraction_confidence=1.0,  # Raw text has full confidence
                    page_number=1  # Simplified for now
                )
                self.db.add(raw_data)
        
        await self.db.commit()
    
    # Similar extraction methods for Options and SPOT would be implemented here
    # For brevity, I'm showing the structure. The actual implementation would
    # follow the same pattern as BMF but with different regex patterns
    
    async def _extract_options_header(self, pdf, import_log_id: int) -> OptionsTradeHeader:
        """Extract Options header information"""
        # Implementation similar to BMF but with Options-specific patterns
        pass
    
    async def _extract_options_trades(self, pdf, import_log_id: int, header_id: int) -> List[OptionsTrade]:
        """Extract Options trades from PDF"""
        # Implementation similar to BMF but with Options-specific patterns
        pass
    
    async def _extract_options_footer(self, pdf, import_log_id: int, header_id: int) -> OptionsTradeFooter:
        """Extract Options footer summary information"""
        # Implementation similar to BMF but with Options-specific patterns
        pass
    
    async def _extract_spot_header(self, pdf, import_log_id: int) -> SpotTradeHeader:
        """Extract SPOT header information"""
        # Implementation similar to BMF but with SPOT-specific patterns
        pass
    
    async def _extract_spot_trades(self, pdf, import_log_id: int, header_id: int) -> List[SpotTrade]:
        """Extract SPOT trades from PDF"""
        # Implementation similar to BMF but with SPOT-specific patterns
        pass
    
    async def _extract_spot_footer(self, pdf, import_log_id: int, header_id: int) -> SpotTradeFooter:
        """Extract SPOT footer summary information"""
        # Implementation similar to BMF but with SPOT-specific patterns
        pass