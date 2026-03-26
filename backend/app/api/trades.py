from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import with_polymorphic
from typing import List, Optional
from datetime import date, datetime

from ..database import get_db
from ..models.transaction import Transaction, TransactionType
from ..models.brokerage_note import BrokerageNote
from ..models.import_logs import ImportLog
from ..schemas.trades import UnifiedTradeResponse

router = APIRouter()


def _parse_csv(value: Optional[str]) -> Optional[List[str]]:
    """Split a comma-separated query param into a list, or return None."""
    if not value:
        return None
    return [v.strip() for v in value.split(",") if v.strip()]


# ── Unified trades endpoint ────────────────────────────────────────────────────

@router.get("/", response_model=List[UnifiedTradeResponse])
async def get_unified_trades(
    doc_type:  Optional[str] = None,   # comma-separated: "bmf,options,spot"
    asset:     Optional[str] = None,   # comma-separated asset codes
    q:         Optional[str] = None,   # Search query
    date_from: Optional[date] = None,
    date_to:   Optional[date] = None,
    skip:      int = 0,
    limit:     int = 100,
    db:        AsyncSession = Depends(get_db)
):
    """
    Unified trades endpoint combining all transactions from the new model.
    """
    types         = _parse_csv(doc_type) or ["bmf", "options", "spot"]
    asset_filter  = _parse_csv(asset)

    market_map = {
        "bmf": "BMF/Futuros",
        "options": "Opções",
        "spot": "Mercado à Vista"
    }
    selected_markets = [market_map[t] for t in types if t in market_map]

    stmt = (
        select(with_polymorphic(Transaction, '*'), BrokerageNote, ImportLog)
        .join(BrokerageNote, Transaction.brokerage_note_id == BrokerageNote.id)
        .join(ImportLog, BrokerageNote.import_log_id == ImportLog.id)
    )

    if selected_markets:
        stmt = stmt.where(Transaction.market.in_(selected_markets))
    
    if asset_filter:
        # Check both ticker and raw name
        from sqlalchemy import or_
        stmt = stmt.where(or_(
            Transaction.ticker.in_(asset_filter),
            Transaction.asset_raw_name.in_(asset_filter)
        ))

    if q:
        from sqlalchemy import or_
        search_query = f"%{q}%"
        stmt = stmt.where(or_(
            Transaction.ticker.ilike(search_query),
            Transaction.asset_raw_name.ilike(search_query),
            Transaction.market.ilike(search_query) # Search by market too
        ))

    if date_from:
        stmt = stmt.where(BrokerageNote.reference_date >= date_from)
    if date_to:
        stmt = stmt.where(BrokerageNote.reference_date <= date_to)

    # Ordering and pagination
    stmt = (
        stmt
        .order_by(BrokerageNote.reference_date.desc(), Transaction.created_at.asc()) # Retain extraction order
        .offset(skip)
        .limit(limit)
    )

    rows = (await db.execute(stmt)).all()
    
    # Reverse mapping for doc_type string in response
    inv_market_map = {v: k for k, v in market_map.items()}

    unified: List[UnifiedTradeResponse] = []
    for trans, note, log in rows:
        unified.append(UnifiedTradeResponse(
            id=trans.id,
            import_log_id=note.import_log_id or 0,
            doc_type=inv_market_map.get(trans.market, "spot"),
            buy_sell="C" if trans.transaction_type == TransactionType.BUY else "V",
            asset=trans.ticker or trans.asset_raw_name,
            asset_raw_name=trans.asset_raw_name,
            option_type=getattr(trans, 'option_type', None),
            security=getattr(trans, 'security', None),
            trade_type=trans.market,
            quantity=float(trans.amount),
            price=float(trans.unit_price),
            value=float(trans.amount * trans.unit_price),
            debit_credit="D" if trans.transaction_type == TransactionType.BUY else "C", # BUY is Debit from balance?
            trade_date=datetime.combine(note.reference_date, datetime.min.time()),
            import_filename=log.filename,
            import_note_number=log.note_number,
            import_broker_name=log.broker_name or "N/A",
            import_account_id=log.account_id,
            import_upload_date=log.upload_date,
            import_final_balance=log.final_balance,
            import_balance_dc=log.balance_dc,
            import_status=log.status.value if log.status else None,
            import_uploaded_by=log.uploaded_by,
            irrf_transaction=float(trans.irrf_transaction or 0),
            settlement_fee=float(trans.settlement_fee or 0),
            registration_fee=float(trans.registration_fee or 0),
            emoluments=float(trans.emoluments or 0),
            operational_fee=float(trans.operational_fee or 0),
            total_b3_fees=float(trans.total_b3_fees or 0),
            total_broker_fees=float(trans.total_broker_fees or 0),
            total_taxes=float(trans.total_taxes or 0),
            note_settlement_fee=float(note.settlement_fee or 0),
            note_registration_fee=float(note.registration_fee or 0),
            note_emoluments=float(note.emoluments or 0),
            note_operational_fee=float(note.operational_fee or 0),
            note_irrf_total=float(note.irrf_total or 0),
            note_total_costs=float(note.total_costs or 0),
        ))

    return unified
