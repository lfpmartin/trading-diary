from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class UnifiedTradeResponse(BaseModel):
    """Unified trade response merging BMF, Options, and SPOT trades into one shape."""
    id:            str
    import_log_id: int
    doc_type:      str            # "bmf" | "options" | "spot"

    # Common trade fields (normalized from per-type column names)
    buy_sell:      Optional[str] = None   # "C" (compra/buy) or "V" (venda/sell)
    asset:         Optional[str] = None   # mercadoria (BMF) or especificacao_titulo (Options/SPOT)
    trade_type:    Optional[str] = None   # tipo_negocio (BMF) or tipo_mercado (Options/SPOT)
    quantity:      Optional[float] = None
    price:         Optional[float] = None  # preco_ajuste
    value:         Optional[float] = None  # valor_operacao (BMF) or valor_operacao_ajuste (Options/SPOT)
    debit_credit:  Optional[str] = None   # "D" or "C"
    trade_date:    Optional[datetime] = None  # from linked header's note_date
    asset_raw_name: Optional[str] = None
    option_type:   Optional[str] = None
    security:      Optional[str] = None

    # Import log summary embedded for the PDF hover card
    import_filename:      Optional[str] = None
    import_note_number:   Optional[str] = None
    import_broker_name:   Optional[str] = None
    import_account_id:    Optional[str] = None
    import_upload_date:   Optional[datetime] = None
    import_final_balance: Optional[float] = None
    import_balance_dc:    Optional[str] = None
    import_status:        Optional[str] = None
    import_uploaded_by:   Optional[str] = None

    # Trade-specific costs
    irrf_transaction:     Optional[float] = 0.0
    settlement_fee:       Optional[float] = 0.0
    registration_fee:     Optional[float] = 0.0
    emoluments:           Optional[float] = 0.0
    operational_fee:      Optional[float] = 0.0
    total_b3_fees:        Optional[float] = 0.0
    total_broker_fees:    Optional[float] = 0.0
    total_taxes:          Optional[float] = 0.0

    # Note-level costs (for the hover card)
    note_settlement_fee:  Optional[float] = 0.0
    note_registration_fee: Optional[float] = 0.0
    note_emoluments:      Optional[float] = 0.0
    note_operational_fee: Optional[float] = 0.0
    note_irrf_total:      Optional[float] = 0.0
    note_total_costs:     Optional[float] = 0.0

    class Config:
        from_attributes = True
