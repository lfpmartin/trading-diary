export interface UnifiedTrade {
  id: string;
  import_log_id: number;
  doc_type: 'bmf' | 'options' | 'spot';

  buy_sell?: 'C' | 'V';
  asset?: string;
  asset_raw_name?: string;
  option_type?: string;
  trade_type?: string;
  quantity?: number;
  price?: number;
  value?: number;
  debit_credit?: 'D' | 'C';
  trade_date?: string;

  // Import log summary (for PDF popover)
  import_filename?: string;
  import_note_number?: string;
  import_broker_name?: string;
  import_account_id?: string;
  import_upload_date?: string;
  import_final_balance?: number;
  import_balance_dc?: 'C' | 'D';
  import_status?: string;
  import_uploaded_by?: string;

  // Transaction specific
  irrf_transaction?: number;
  settlement_fee?: number;
  registration_fee?: number;
  emoluments?: number;
  operational_fee?: number;
  total_b3_fees?: number;
  total_broker_fees?: number;
  total_taxes?: number;

  // Note-level costs (for popover)
  note_settlement_fee?: number;
  note_registration_fee?: number;
  note_emoluments?: number;
  note_operational_fee?: number;
  note_irrf_total?: number;
  note_total_costs?: number;
}
