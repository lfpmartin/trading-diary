import axios from 'axios';
import { ImportLog } from '../types/imports';
import { UnifiedTrade } from '../types/trades';

const BASE_URL = 'http://localhost:8000/api/v1';

const apiClient = axios.create({
  baseURL: BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// ─── Imports / Upload ────────────────────────────────────────────────────────

export const uploadPDF = async (
  file: File,
  onUploadProgress?: (progress: number) => void,
  uploadedBy?: string,
  password?: string,
): Promise<ImportLog> => {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('uploaded_by', uploadedBy || 'Usuário Padrão');
  if (password) {
    formData.append('password', password);
  }

  const response = await apiClient.post<ImportLog>('/imports/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: (event) => {
      if (event.total && onUploadProgress) {
        const percent = Math.round((event.loaded * 100) / event.total);
        onUploadProgress(percent);
      }
    },
  });

  return response.data;
};

export const getImports = async (): Promise<ImportLog[]> => {
  const response = await apiClient.get<ImportLog[]>('/imports/');
  return response.data;
};

export const getImportById = async (id: number): Promise<ImportLog> => {
  const response = await apiClient.get<ImportLog>(`/imports/${id}`);
  return response.data;
};

export const deleteImport = async (id: number): Promise<{ message: string }> => {
  const response = await apiClient.delete<{ message: string }>(`/imports/${id}`);
  return response.data;
};

// ─── Trades ──────────────────────────────────────────────────────────────────

export interface TradeFilters {
  doc_type?: string;   // comma-separated: "bmf,options,spot"
  asset?: string;      // comma-separated asset codes
  date_from?: string;  // "YYYY-MM-DD"
  date_to?: string;
  q?: string;
  skip?: number;
  limit?: number;
}

export const getTrades = async (filters: TradeFilters = {}): Promise<UnifiedTrade[]> => {
  const params = new URLSearchParams();
  if (filters.doc_type)       params.set('doc_type',  filters.doc_type);
  if (filters.asset)          params.set('asset',     filters.asset);
  if (filters.date_from)      params.set('date_from', filters.date_from);
  if (filters.date_to)        params.set('date_to',   filters.date_to);
  if (filters.q)               params.set('q',         filters.q);
  if (filters.skip  != null)  params.set('skip',      String(filters.skip));
  if (filters.limit != null)  params.set('limit',     String(filters.limit));

  const response = await apiClient.get<UnifiedTrade[]>(`/trades/?${params}`);
  return response.data;
};

// ─── Admin ──────────────────────────────────────────────────────────────────

export const clearDatabase = async (): Promise<{ message: string }> => {
  const response = await apiClient.delete<{ message: string }>('/admin/clear-database');
  return response.data;
};

export default apiClient;

