from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from ..database import Base
from .base import TimestampMixin

class BmfTradeHeader(Base, TimestampMixin):
    __tablename__ = "bmf_trades_header"

    id = Column(Integer, primary_key=True, index=True)
    import_log_id = Column(Integer, ForeignKey("import_logs.id"), nullable=False)
    
    # Header fields from BMF PDF
    broker_name = Column(String(255), nullable=True)
    broker_cnpj = Column(String(20), nullable=True)
    broker_address = Column(Text, nullable=True)
    broker_phone = Column(String(50), nullable=True)
    broker_email = Column(String(255), nullable=True)
    broker_website = Column(String(255), nullable=True)
    broker_sac = Column(String(255), nullable=True)
    broker_ouvidoria = Column(String(255), nullable=True)
    
    client_name = Column(String(255), nullable=True)
    client_cpf_cnpj = Column(String(20), nullable=True)
    client_address = Column(Text, nullable=True)
    client_phone = Column(String(50), nullable=True)
    client_code = Column(String(50), nullable=True)
    
    note_number = Column(String(50), nullable=True)
    note_date = Column(DateTime, nullable=True)
    folha_number = Column(String(50), nullable=True)
    
    # Relationships
    import_log = relationship("ImportLog", back_populates="bmf_trades")
    trades = relationship("BmfTrade", back_populates="header")
    footer = relationship("BmfTradeFooter", uselist=False, back_populates="header")

class BmfTrade(Base, TimestampMixin):
    __tablename__ = "bmf_trades"

    id = Column(Integer, primary_key=True, index=True)
    import_log_id = Column(Integer, ForeignKey("import_logs.id"), nullable=False)
    header_id = Column(Integer, ForeignKey("bmf_trades_header.id"), nullable=False)
    raw_pdf_data_id = Column(Integer, ForeignKey("raw_pdf_data.id"), nullable=True)
    
    # Trade details from BMF PDF
    buy_sell = Column(String(10), nullable=True)  # "C" (Buy) / "V" (Sell)
    mercadoria = Column(String(50), nullable=True)  # "VWDOJ26", "CWINJ26", "VWINJ26"
    vencimento = Column(String(20), nullable=True)  # "01/04/2026", "15/04/2026"
    quantidade = Column(Float, nullable=True)  # Numeric values like "25.2", "15.2"
    preco_ajuste = Column(Float, nullable=True)  # Values like "81,5000", "80,0000"
    tipo_negocio = Column(String(50), nullable=True)  # "DAY TRADE"
    valor_operacao = Column(Float, nullable=True)  # Values like "687,96", "717,96"
    debito_credito = Column(String(10), nullable=True)  # "D" (Debit) / "C" (Credit)
    taxa_operacional = Column(Float, nullable=True)
    
    # Relationships
    import_log = relationship("ImportLog", back_populates="bmf_trades")
    header = relationship("BmfTradeHeader", back_populates="trades")
    raw_pdf_data = relationship("RawPdfData", back_populates="bmf_trade")

class BmfTradeFooter(Base, TimestampMixin):
    __tablename__ = "bmf_trades_footer"

    id = Column(Integer, primary_key=True, index=True)
    header_id = Column(Integer, ForeignKey("bmf_trades_header.id"), nullable=False)
    
    # Summary fields from BMF footer
    debentures_clearing = Column(Float, nullable=True)
    vendas_vista = Column(Float, nullable=True)
    compras_vista = Column(Float, nullable=True)
    opcoes_compras = Column(Float, nullable=True)
    opcoes_vendas = Column(Float, nullable=True)
    operacoes_termo = Column(Float, nullable=True)
    valor_oper_titulos_publicos = Column(Float, nullable=True)
    valor_liquido_operacoes = Column(Float, nullable=True)
    taxa_liquidacao_cppd = Column(Float, nullable=True)
    taxa_registro = Column(Float, nullable=True)
    total_cblc = Column(Float, nullable=True)
    taxa_termo_opcoes = Column(Float, nullable=True)
    taxa_ana = Column(Float, nullable=True)
    emolumentos = Column(Float, nullable=True)
    total_bovespa_soma = Column(Float, nullable=True)
    taxa_clearing = Column(Float, nullable=True)
    taxa_execucao = Column(Float, nullable=True)
    taxa_execucao_casa = Column(Float, nullable=True)
    irrf_base = Column(Float, nullable=True)
    outras_bovespa = Column(Float, nullable=True)
    total_corretagem_despesas = Column(Float, nullable=True)
    liquido_data = Column(Float, nullable=True)
    
    # BMF-specific footer fields
    ajuste_posicao = Column(Float, nullable=True)
    ajuste_day_trade = Column(Float, nullable=True)
    total_despesas = Column(Float, nullable=True)
    irrf_day_trade_proj = Column(Float, nullable=True)
    taxa_registro_bmf = Column(Float, nullable=True)
    taxas_bmf_emol_fgar = Column(Float, nullable=True)
    irrf = Column(Float, nullable=True)
    compra_disponivel = Column(Float, nullable=True)
    venda_opcoes = Column(Float, nullable=True)
    compra_opcoes = Column(Float, nullable=True)
    valor_negocios = Column(Float, nullable=True)
    venda_disponivel = Column(Float, nullable=True)
    outros_custos = Column(Float, nullable=True)
    iss = Column(Float, nullable=True)
    total_liquido = Column(Float, nullable=True)
    total_liquido_nota = Column(Float, nullable=True)
    
    # Relationships
    header = relationship("BmfTradeHeader", back_populates="footer")