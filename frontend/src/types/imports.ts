export interface ImportLog {
  id: number;
  filename: string;
  upload_date: string;
  document_type: 'bmf' | 'options' | 'spot';
  status: 'pending' | 'processing' | 'completed' | 'failed';
  processed_records?: number;
  errors?: any;
  // Denormalized PDF header/footer fields
  uploaded_by?: string;
  account_id?: string;
  trade_date?: string;
  note_number?: string;
  broker_name?: string;
  final_balance?: number;
  balance_dc?: 'C' | 'D';
}

export interface ImportStatus {
  id: number;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  processed_records: number;
  errors: Array<{ error: string }> | null;
  progress: number;
}

export interface UploadFileItem {
  file: File;
  id: string;
  status: 'queued' | 'uploading' | 'completed' | 'failed';
  progress: number;
  result?: ImportLog;
  error?: string;
}
