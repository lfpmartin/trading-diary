import React, { useState, useEffect, useCallback } from 'react';
import { uploadPDF, getImports } from '../../services/api';
import { ImportLog } from '../../types/imports';
import { useTranslation } from 'react-i18next';

const UploadPage: React.FC = () => {
  const { t, i18n } = useTranslation();
  const [file, setFile] = useState<File | null>(null);
  const [password, setPassword] = useState('');
  const [logs, setLogs] = useState<ImportLog[]>([]);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchLogs = useCallback(async () => {
    try {
      const data = await getImports();
      setLogs((data || []).slice(0, 20));
    } catch (e) {
      console.error('Error fetching logs:', e);
    }
  }, []);

  useEffect(() => {
    fetchLogs();
  }, [fetchLogs]);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;
    setUploading(true);
    setError(null);
    try {
      await uploadPDF(file, undefined, 'Trading Desk', password);
      setFile(null);
      setPassword('');
      fetchLogs();
    } catch (err: any) {
      setError(err?.response?.data?.message || 'Upload failed.');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="space-y-8">
      <div className="border-b border-slate-200 dark:border-slate-800 pb-4">
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white tracking-tight">{t('upload.title')}</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">{t('upload.subtitle')}</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 items-start">
        <div className="lg:col-span-1 border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 rounded-lg p-6 shadow-sm shadow-slate-200/50 dark:shadow-none transition-colors">
          <h2 className="text-sm font-bold text-slate-500 dark:text-slate-400 uppercase tracking-widest mb-4">{t('upload.new_import')}</h2>
          <form onSubmit={handleUpload} className="space-y-6">
            <div>
              <label className="block text-[11px] font-bold text-slate-400 dark:text-slate-500 uppercase tracking-widest mb-1.5">{t('upload.pdf_document')}</label>
              <div className="relative group">
                <input type="file" accept=".pdf" onChange={(e) => setFile(e.target.files?.[0] || null)} className="absolute inset-0 opacity-0 cursor-pointer z-10 w-full h-full" />
                <div className={`border-2 border-dashed rounded-md p-4 text-center transition-all ${file ? 'border-slate-800 dark:border-white bg-slate-50 dark:bg-slate-800' : 'border-slate-200 dark:border-slate-800 group-hover:border-slate-400 dark:group-hover:border-slate-600'}`}>
                  <p className="text-xs font-medium text-slate-600 dark:text-slate-300 truncate">{file ? file.name : t('upload.drop_placeholder')}</p>
                </div>
              </div>
            </div>

            <div>
              <label className="block text-[11px] font-bold text-slate-400 dark:text-slate-500 uppercase tracking-widest mb-1.5">{t('upload.password_label')}</label>
              <input type="password" value={password} autoComplete="off" onChange={(e) => setPassword(e.target.value)} placeholder="••••••••" className="w-full px-4 py-2 text-sm bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-900/10 dark:focus:ring-white/10 dark:text-white transition-all font-mono" />
              <p className="mt-1.5 text-[10px] text-slate-400 dark:text-slate-600 italic font-medium leading-relaxed">{t('upload.password_hint')}</p>
            </div>

            {error && <div className="p-3 bg-red-50 dark:bg-red-500/10 border border-red-100 dark:border-red-500/20 rounded-md text-[11px] text-red-600 dark:text-red-400 font-bold uppercase">{t('upload.error_prefix')}: {error}</div>}

            <button type="submit" disabled={!file || uploading} className="w-full h-11 bg-slate-900 dark:bg-white text-white dark:text-slate-900 text-xs font-bold uppercase tracking-widest rounded-md hover:bg-slate-800 dark:hover:bg-slate-200 active:scale-[0.98] transition-all disabled:bg-slate-200 dark:disabled:bg-slate-800">{uploading ? t('upload.processing') : t('upload.initialize')}</button>
          </form>
        </div>

        <div className="lg:col-span-2 border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/50 rounded-lg overflow-hidden shadow-sm shadow-slate-200/50 dark:shadow-none transition-colors">
          <div className="px-6 py-4 bg-slate-50 dark:bg-slate-800/50 border-b border-slate-200 dark:border-slate-800 flex justify-between items-center">
            <h2 className="text-sm font-bold text-slate-500 dark:text-slate-400 uppercase tracking-widest">{t('upload.history')}</h2>
            <button onClick={fetchLogs} className="text-[10px] font-bold text-slate-400 dark:text-slate-500 hover:text-slate-900 dark:hover:text-white uppercase tracking-widest transition-colors">{t('upload.refresh')}</button>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left">
              <thead>
                <tr className="border-b border-slate-100 dark:border-slate-800 bg-white/50 dark:bg-transparent">
                  <th className="px-6 py-3 text-[10px] font-bold text-slate-400 dark:text-slate-500 uppercase tracking-widest">{t('upload.time')}</th>
                  <th className="px-6 py-3 text-[10px] font-bold text-slate-400 dark:text-slate-500 uppercase tracking-widest">{t('upload.filename')}</th>
                  <th className="px-6 py-3 text-[10px] font-bold text-slate-400 dark:text-slate-500 uppercase tracking-widest text-right">{t('upload.status')}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-50 dark:divide-slate-800/50">
                {logs.length > 0 ? logs.map((log) => (
                  <tr key={log.id} className="hover:bg-slate-50/50 dark:hover:bg-slate-800/30 transition-colors">
                    <td className="px-6 py-4 text-xs font-mono text-slate-500 dark:text-slate-500 whitespace-nowrap">
                      {new Date(log.upload_date).toLocaleString(i18n.language, {
                        day: '2-digit',
                        month: '2-digit',
                        year: 'numeric',
                        hour: '2-digit',
                        minute: '2-digit'
                      })}
                    </td>
                    <td className="px-6 py-4 text-xs font-semibold text-slate-700 dark:text-slate-300 break-all">{log.filename}</td>
                    <td className="px-6 py-4 text-right">
                      <span className={`inline-flex px-2 py-0.5 text-[9px] font-bold uppercase tracking-widest rounded-full ${log.status === 'completed' ? 'bg-emerald-50 dark:bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 border border-emerald-100 dark:border-emerald-500/20' : 'bg-amber-50 dark:bg-amber-500/10 text-amber-700 dark:text-amber-400 border border-amber-100 dark:border-amber-500/20'}`}>
                        {t(`upload.status_labels.${log.status}`, log.status)}
                      </span>
                    </td>
                  </tr>
                )) : <tr><td colSpan={3} className="px-6 py-12 text-center text-slate-400 dark:text-slate-600 text-xs italic">{t('upload.no_history')}</td></tr>}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};

export default UploadPage;
