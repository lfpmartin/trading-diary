import React, { useState, useEffect, useMemo } from 'react';
import { getImports, deleteImport } from '../../services/api';
import { ImportLog } from '../../types/imports';
import { useTranslation } from 'react-i18next';
import { Search, Info, Trash2, FileText, ChevronRight, X, Calendar } from 'lucide-react';
import { DateRangePicker } from '../../components/common/DateRangePicker';
import ConfirmModal from '../../components/common/ConfirmModal';

const NotesPage: React.FC = () => {
  const { t, i18n } = useTranslation();
  const [notes, setNotes] = useState<ImportLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [deletingId, setDeletingId] = useState<number | null>(null);
  
  // Modal state
  const [showConfirm, setShowConfirm] = useState(false);
  const [noteToDelete, setNoteToDelete] = useState<number | null>(null);

  const fetchNotes = async () => {
    try {
      const data = await getImports();
      setNotes(data || []);
    } catch (error) {
      console.error('Error fetching notes:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchNotes();
  }, []);

  const confirmDelete = (id: number) => {
    setNoteToDelete(id);
    setShowConfirm(true);
  };

  const handleDelete = async () => {
    if (noteToDelete === null) return;

    const id = noteToDelete;
    setDeletingId(id);
    try {
      await deleteImport(id);
      setNotes(prev => prev.filter(n => n.id !== id));
    } catch (error) {
      console.error('Error deleting note:', error);
      alert(t('notes.delete_error'));
    } finally {
      setDeletingId(null);
      setNoteToDelete(null);
    }
  };

  const filteredNotes = useMemo(() => {
    let result = notes;

    if (startDate) {
      result = result.filter(n => n.trade_date && n.trade_date.split('T')[0] >= startDate);
    }
    if (endDate) {
      result = result.filter(n => n.trade_date && n.trade_date.split('T')[0] <= endDate);
    }

    if (!filter) return result;
    const lowerFilter = filter.toLowerCase();
    return result.filter(n => 
      n.broker_name?.toLowerCase().includes(lowerFilter) ||
      n.note_number?.toLowerCase().includes(lowerFilter) ||
      n.filename.toLowerCase().includes(lowerFilter)
    );
  }, [notes, filter, startDate, endDate]);

  if (loading) return (
    <div className="flex items-center justify-center h-64 text-slate-400 dark:text-slate-600 font-medium animate-pulse">
      {t('notes.loading', 'Loading Notes...')}
    </div>
  );

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-end pb-4 border-b border-slate-200 dark:border-slate-800">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white tracking-tight">{t('notes.title')}</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">{t('notes.subtitle')}</p>
        </div>
        <div className="flex gap-4 items-center flex-wrap justify-end">
          <DateRangePicker 
            startDate={startDate}
            endDate={endDate}
            onChange={(start, end) => {
              setStartDate(start);
              setEndDate(end);
            }}
          />
          <div className="relative">
            <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
            <input 
              type="text" 
              placeholder={t('notes.search_placeholder')}
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
              className="w-64 pl-9 pr-4 py-2 text-sm bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-900/10 focus:border-slate-900 dark:focus:border-white transition-all dark:text-white"
            />
          </div>
          <div className="text-xs font-semibold text-slate-400 dark:text-slate-500 uppercase tracking-widest bg-slate-100 dark:bg-slate-800 px-3 py-2 rounded-md whitespace-nowrap">
            {t('trades.total', 'TOTAL')}: {filteredNotes.length}
          </div>
        </div>
      </div>

      <div className="bg-white dark:bg-slate-900/50 border border-slate-200 dark:border-slate-800 rounded-lg shadow-sm shadow-slate-200/50 dark:shadow-none overflow-hidden">
        <div className="w-full overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-slate-50/80 dark:bg-slate-800/50 border-b border-slate-200 dark:border-slate-800">
                <th className="px-4 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">{t('notes.date')}</th>
                <th className="px-4 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">{t('notes.broker')}</th>
                <th className="px-4 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">{t('notes.number')}</th>
                <th className="px-4 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">{t('notes.filename')}</th>
                <th className="px-4 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider text-right">{t('notes.balance')}</th>
                <th className="px-4 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider text-right">{t('notes.records', 'Records')}</th>
                <th className="px-4 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider text-right">{t('upload.status')}</th>
                <th className="px-4 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider text-right">{t('notes.import_date')}</th>
                <th className="px-4 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider text-center">{t('notes.actions')}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {filteredNotes.map((note) => (
                <tr key={note.id} className="hover:bg-slate-50/50 dark:hover:bg-slate-800/30 transition-colors group">
                  <td className="px-4 py-1.5 text-xs font-mono text-slate-600 dark:text-slate-400 whitespace-nowrap">
                    {note.trade_date ? new Date(note.trade_date).toLocaleDateString(i18n.language) : '-'}
                  </td>
                  <td className="px-4 py-1.5 font-bold text-slate-900 dark:text-white truncate max-w-[150px] text-xs uppercase">
                    {note.broker_name || '-'}
                  </td>
                  <td className="px-4 py-1.5 text-xs font-semibold text-slate-600 dark:text-slate-400 whitespace-nowrap">
                    {note.note_number || '-'}
                  </td>
                  <td className="px-4 py-1.5">
                    <div className="flex items-center gap-2 group/file">
                      <FileText size={14} className="text-slate-300 dark:text-slate-600 group-hover/file:text-blue-500 transition-colors" />
                      <span className="text-[10px] text-slate-500 dark:text-slate-500 break-all select-all font-medium" title={note.filename}>
                        {note.filename}
                      </span>
                    </div>
                  </td>
                  <td className={`px-4 py-1.5 text-xs font-bold text-right tabular-nums whitespace-nowrap ${
                    note.balance_dc === 'C' 
                    ? 'text-emerald-600 dark:text-emerald-400' 
                    : 'text-rose-600 dark:text-rose-400'
                  }`}>
                    {note.final_balance != null ? `${note.balance_dc === 'C' ? '+' : '-'} R$ ${note.final_balance.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}` : '-'}
                  </td>
                  <td className="px-4 py-1.5 text-right">
                    <span className="bg-slate-100 dark:bg-slate-800 px-2 py-0.5 rounded text-[10px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-tighter">
                      {note.processed_records} OP
                    </span>
                  </td>
                  <td className="px-4 py-1.5 text-right">
                    <span className={`inline-flex px-1.5 py-0.5 text-[9px] font-bold uppercase tracking-widest rounded ${note.status === 'completed' ? 'bg-emerald-50 dark:bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 border border-emerald-100 dark:border-emerald-500/20' : 'bg-amber-50 dark:bg-amber-500/10 text-amber-700 dark:text-amber-400 border border-amber-100 dark:border-amber-500/20'}`}>
                      {t(`upload.status_labels.${note.status}`, note.status)}
                    </span>
                  </td>
                  <td className="px-4 py-1.5 text-right text-[10px] font-medium text-slate-400 dark:text-slate-500 whitespace-nowrap">
                    {new Date(note.upload_date).toLocaleString(i18n.language, {
                      day: '2-digit',
                      month: '2-digit',
                      year: 'numeric',
                      hour: '2-digit',
                      minute: '2-digit'
                    })}
                  </td>
                  <td className="px-4 py-1.5 text-center">
                    <button
                      onClick={() => confirmDelete(note.id)}
                      disabled={deletingId === note.id}
                      className="p-1 text-slate-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-500/10 rounded-md transition-all disabled:opacity-50 disabled:cursor-not-allowed group/del"
                      title={t('common.delete', 'Delete')}
                    >
                      <Trash2 size={14} className={deletingId === note.id ? 'animate-pulse' : ''} />
                    </button>
                  </td>
                </tr>
              ))}
              {filteredNotes.length === 0 && (
                <tr>
                  <td colSpan={9} className="px-6 py-12 text-center text-slate-400 dark:text-slate-600 text-sm italic">
                    {t('notes.no_records', 'No brokerage notes found.')}
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      <ConfirmModal 
        isOpen={showConfirm}
        onClose={() => {
          setShowConfirm(false);
          setNoteToDelete(null);
        }}
        onConfirm={handleDelete}
        title={t('notes.delete_confirm_title')}
        message={t('notes.delete_confirm')}
        confirmLabel={t('common.delete')}
      />
    </div>
  );
};

export default NotesPage;
