from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from ..database import Base
from .base import TimestampMixin

class OptionsTradeHeader(Base, TimestampMixin):
    __tablename__ = "options_trades_header"

    id = Column(Integer, primary_key=True, index=True)
    import_log_id = Column(Integer, ForeignKey("import_logs.id"), nullable=False)
    
    # Header fields from Options PDF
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
    import_log = relationship("ImportLog", back_populates="options_trades")
    trades = relationship("OptionsTrade", back_populates="header")
    footer = relationship("OptionsTradeFooter", uselist=False, back_populates="header")

class OptionsTrade(Base, TimestampMixin):
    __tablename__ = "options_trades"

    id = Column(Integer, primary_key=True, index=True)
    import_log_id = Column(Integer, ForeignKey("import_logs.id"), nullable=False)
    header_id = Column(Integer, ForeignKey("options_trades_header.id"), nullable=False)
    raw_pdf_data_id = Column(Integer, ForeignKey("raw_pdf_data.id"), nullable=True)
    
    # Trade details from Options PDF
    negociacao = Column(String(50), nullable=True)  # Trade negotiation number
    buy_sell = Column(String(10), nullable=True)  # "C" (Buy) / "V" (Sell)
    tipo_mercado = Column(String(50), nullable=True)  # "VISTA", "OP", "COP"
    prazo = Column(String(50), nullable=True)  # Expiration date
    especificacao_titulo = Column(String(100), nullable=True)  # "BOVAC182W", "BOVAO165"
    observacoes = Column(String(255), nullable=True)  # Observations
    quantidade = Column(Float, nullable=True)  # Quantity
    preco_ajuste = Column(Float, nullable=True)  # Price adjustment
    valor_operacao_ajuste = Column(Float, nullable=True)  # Operation value adjustment
    debito_credito = Column(String(10), nullable=True)  # "D" (Debit) / "C" (Credit)
    
    # Relationships
    import_log = relationship("ImportLog", back_populates="options_trades")
    header = relationship("OptionsTradeHeader", back_populates="trades")
    raw_pdf_data = relationship("RawPdfData", back_populates="options_trade")

class OptionsTradeFooter(Base, TimestampMixin):
    __tablename__ = "options_trades_footer"

    id = Column(Integer, primary_key=True, index=True)
    header_id = Column(Integer, ForeignKey("options_trades_header.id"), nullable=False)
    
    # Summary fields from Options footer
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
    
    # Options-specific footer fields
    taxa_transferencia_ativos = Column(Float, nullable=True)
    depositaria = Column(String(50), nullable=True)
    
    # Relationships
    header = relationship("OptionsTradeHeader", back_populates="footer")