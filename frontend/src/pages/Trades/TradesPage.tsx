import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useParams } from 'react-router-dom';
import { getTrades } from '../../services/api';
import { UnifiedTrade } from '../../types/trades';
import SearchPlaceholder from '../../components/Trades/SearchPlaceholder';
import { DateRangePicker } from '../../components/common/DateRangePicker';
import { useTranslation } from 'react-i18next';
import { FileText, Info, Loader2 } from 'lucide-react';

const TradesPage: React.FC = () => {
  const { t } = useTranslation();
  const { type } = useParams<{ type?: string }>();
  const [trades, setTrades] = useState<UnifiedTrade[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const [filter, setFilter] = useState('');
  const [debouncedFilter, setDebouncedFilter] = useState('');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [skip, setSkip] = useState(0);
  const [hasMore, setHasMore] = useState(true);
  const PAGE_SIZE = 100;

  // Debounce filter
  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedFilter(filter);
    }, 500);
    return () => clearTimeout(timer);
  }, [filter]);

  // Reset when filters change
  useEffect(() => {
    setTrades([]);
    setSkip(0);
    setHasMore(true);
  }, [startDate, endDate, debouncedFilter, type]);

  const fetchTrades = useCallback(async (currentSkip: number) => {
    try {
      if (currentSkip === 0) setLoading(true);
      else setLoadingMore(true);

      const data = await getTrades({ 
        date_from: startDate || undefined, 
        date_to: endDate || undefined,
        doc_type: type,
        q: debouncedFilter || undefined,
        skip: currentSkip,
        limit: PAGE_SIZE
      });
      
      if (data.length < PAGE_SIZE) {
        setHasMore(false);
      }
      
      setTrades(prev => currentSkip === 0 ? data : [...prev, ...data]);
    } catch (error) {
      console.error('Error fetching trades:', error);
    } finally {
      setLoading(false);
      setLoadingMore(false);
    }
  }, [startDate, endDate, debouncedFilter, type]);

  useEffect(() => {
    fetchTrades(skip);
  }, [fetchTrades, skip]);

  const observer = useRef<IntersectionObserver | null>(null);
  const lastElementRef = useCallback((node: HTMLDivElement | null) => {
    if (loading || loadingMore) return;
    if (observer.current) observer.current.disconnect();
    observer.current = new IntersectionObserver(entries => {
      if (entries[0].isIntersecting && hasMore) {
        setSkip(prev => prev + PAGE_SIZE);
      }
    });
    if (node) observer.current.observe(node);
  }, [loading, loadingMore, hasMore]);

  const getPageTitle = () => {
    switch(type) {
      case 'bmf': return t('sidebar.bmf');
      case 'options': return t('sidebar.options');
      case 'spot': return t('sidebar.spot');
      default: return t('trades.title');
    }
  };

  if (loading && skip === 0) return (
    <div className="flex items-center justify-center h-64 text-slate-400 dark:text-slate-600 font-medium animate-pulse">
      {t('trades.loading', 'Loading Registry...')}
    </div>
  );

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-end pb-4 border-b border-slate-200 dark:border-slate-800">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white tracking-tight">{getPageTitle()}</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">{t('trades.subtitle')}</p>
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
          <input 
            type="text" 
            placeholder={t('trades.search_placeholder')}
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            className="w-64 px-4 py-2 text-sm bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-md focus:outline-none focus:ring-2 focus:ring-slate-900/10 focus:border-slate-900 dark:focus:border-white transition-all dark:text-white"
          />
          <div className="text-xs font-semibold text-slate-400 dark:text-slate-500 uppercase tracking-widest bg-slate-100 dark:bg-slate-800 px-3 py-2 rounded-md whitespace-nowrap">
            {t('trades.total')}: {trades.length}
          </div>
        </div>
      </div>

      <div className="bg-white dark:bg-slate-900/50 border border-slate-200 dark:border-slate-800 rounded-lg shadow-sm shadow-slate-200/50 dark:shadow-none overflow-visible">
        <div className="w-full">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-slate-50/80 dark:bg-slate-800/50 border-b border-slate-200 dark:border-slate-800">
                <th className="px-4 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">{t('trades.date')}</th>
                <th className="px-4 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">{t('trades.asset')}</th>
                <th className="px-4 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">{t('trades.market')}</th>
                <th className="px-4 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">{t('trades.action')}</th>
                <th className="px-4 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider text-right">{t('trades.qty')}</th>
                <th className="px-4 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider text-right">{t('trades.price')}</th>
                <th className="px-4 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider text-right">{t('trades.net_value')}</th>
                <th className="px-3 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider text-right whitespace-nowrap">
                  <div className="flex items-center justify-end gap-1">
                    {t('trades.b3_fees')}
                    <div className="relative group/tooltip inline-block">
                      <Info size={10} className="text-slate-300 dark:text-slate-600 cursor-help" />
                      <div className="invisible group-hover/tooltip:visible absolute right-0 top-full mt-2 z-50 w-64 p-3 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-xl text-left normal-case tracking-normal whitespace-normal animate-in fade-in zoom-in duration-150 origin-top-right">
                        <p className="text-[11px] font-bold text-slate-900 dark:text-white mb-1.5">{t('trades.b3_fees')}</p>
                        <p className="text-[10px] text-slate-600 dark:text-slate-400 leading-normal mb-2">{t('trades.b3_fees_disclaimer')}</p>
                        <div className="pt-2 border-t border-slate-100 dark:border-slate-700">
                          <p className="text-[9px] text-slate-400 italic font-medium">{t('trades.tooltip_group_fees')}</p>
                        </div>
                        <div className="absolute -top-1 right-1.5 w-2 h-2 bg-white dark:bg-slate-800 border-l border-t border-slate-200 dark:border-slate-700 rotate-45"></div>
                      </div>
                    </div>
                  </div>
                </th>
                <th className="px-3 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider text-right whitespace-nowrap">
                  <div className="flex items-center justify-end gap-1">
                    {t('trades.broker_fees')}
                    <div className="relative group/tooltip inline-block">
                      <Info size={10} className="text-slate-300 dark:text-slate-600 cursor-help" />
                      <div className="invisible group-hover/tooltip:visible absolute right-0 top-full mt-2 z-50 w-64 p-3 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-xl text-left normal-case tracking-normal whitespace-normal animate-in fade-in zoom-in duration-150 origin-top-right">
                        <p className="text-[11px] font-bold text-slate-900 dark:text-white mb-1.5">{t('trades.broker_fees')}</p>
                        <p className="text-[10px] text-slate-600 dark:text-slate-400 leading-normal mb-2">{t('trades.broker_fees_disclaimer')}</p>
                        <div className="pt-2 border-t border-slate-100 dark:border-slate-700">
                          <p className="text-[9px] text-slate-400 italic font-medium">{t('trades.tooltip_group_fees')}</p>
                        </div>
                        <div className="absolute -top-1 right-1.5 w-2 h-2 bg-white dark:bg-slate-800 border-l border-t border-slate-200 dark:border-slate-700 rotate-45"></div>
                      </div>
                    </div>
                  </div>
                </th>
                <th className="px-3 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider text-right whitespace-nowrap">
                  <div className="flex items-center justify-end gap-1">
                    {t('trades.taxes')}
                    <div className="relative group/tooltip inline-block">
                      <Info size={10} className="text-slate-300 dark:text-slate-600 cursor-help" />
                      <div className="invisible group-hover/tooltip:visible absolute right-0 top-full mt-2 z-50 w-64 p-3 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg shadow-xl text-left normal-case tracking-normal whitespace-normal animate-in fade-in zoom-in duration-150 origin-top-right">
                        <p className="text-[11px] font-bold text-slate-900 dark:text-white mb-1.5">{t('trades.taxes')}</p>
                        <p className="text-[10px] text-slate-600 dark:text-slate-400 leading-normal mb-2">{t('trades.taxes_disclaimer')}</p>
                        <div className="pt-2 border-t border-slate-100 dark:border-slate-700">
                          <p className="text-[9px] text-slate-400 italic font-medium">{t('trades.tooltip_group_fees')}</p>
                        </div>
                        <div className="absolute -top-1 right-1.5 w-2 h-2 bg-white dark:bg-slate-800 border-l border-t border-slate-200 dark:border-slate-700 rotate-45"></div>
                      </div>
                    </div>
                  </div>
                </th>
                <th className="px-4 py-2 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider text-center max-w-[40px]">{t('trades.source', 'Source')}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {trades.map((trade, idx) => (
                <tr key={trade.id || idx} className="hover:bg-slate-50/50 dark:hover:bg-slate-800/30 transition-colors group">
                  <td className="px-4 py-1.5 text-xs font-mono text-slate-600 dark:text-slate-400 whitespace-nowrap">
                    {trade.trade_date ? new Date(trade.trade_date).toLocaleDateString('pt-BR') : '-'}
                  </td>
                  <td className="px-4 py-1.5">
                    <div className="flex flex-col group/asset">
                      <span className="font-bold text-slate-900 dark:text-white tracking-tight text-xs uppercase">
                        {trade.asset}
                      </span>
                      {trade.asset_raw_name && trade.asset_raw_name !== trade.asset && (
                        <span className="text-[9px] text-slate-500 dark:text-slate-500 truncate max-w-[120px]" title={trade.asset_raw_name}>
                          {trade.asset_raw_name}
                        </span>
                      )}
                    </div>
                  </td>
                  <td className="px-4 py-1.5">
                    <div className="flex flex-col">
                      <span className="text-[10px] font-medium text-slate-400 dark:text-slate-500 uppercase tracking-wide">
                        {trade.trade_type || trade.doc_type}
                      </span>
                      {trade.option_type && (
                        <span className="text-[9px] font-bold text-blue-600 dark:text-blue-400">
                          {trade.option_type}
                        </span>
                      )}
                    </div>
                  </td>
                  <td className="px-4 py-1.5 text-xs">
                    <span className={`inline-flex px-1.5 py-0.5 text-[9px] font-bold uppercase tracking-wide rounded ${
                      trade.buy_sell === 'C'
                      ? 'bg-emerald-50 dark:bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 border border-emerald-200 dark:border-emerald-500/20'
                      : 'bg-rose-50 dark:bg-rose-500/10 text-rose-700 dark:text-rose-400 border border-rose-200 dark:border-rose-500/20'
                    }`}>
                      {trade.buy_sell === 'C' ? t('trades.buy') : t('trades.sell')}
                    </span>
                  </td>
                  <td className="px-4 py-1.5 text-xs text-slate-700 dark:text-slate-300 font-medium text-right tabular-nums">{trade.quantity}</td>
                  <td className="px-4 py-1.5 text-xs text-slate-700 dark:text-slate-300 font-medium text-right tabular-nums">
                    {trade.price?.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
                  </td>
                  <td className={`px-4 py-1.5 text-xs font-bold text-right tabular-nums whitespace-nowrap ${
                    trade.debit_credit === 'C' 
                    ? 'text-emerald-600 dark:text-emerald-400' 
                    : 'text-rose-600 dark:text-rose-400'
                  }`}>
                    {trade.debit_credit === 'C' ? '+' : '-'} R$ {trade.value?.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
                  </td>
                  <td className="px-3 py-1.5 text-[10px] text-slate-500 dark:text-slate-400 text-right tabular-nums">
                    {trade.total_b3_fees && trade.total_b3_fees > 0 ? `- R$ ${trade.total_b3_fees.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}` : '-'}
                  </td>
                  <td className="px-3 py-1.5 text-[10px] text-slate-500 dark:text-slate-400 text-right tabular-nums">
                    {trade.total_broker_fees && trade.total_broker_fees > 0 ? `- R$ ${trade.total_broker_fees.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}` : '-'}
                  </td>
                  <td className="px-3 py-1.5 text-[10px] text-slate-500 dark:text-slate-400 text-right tabular-nums">
                    {trade.total_taxes && trade.total_taxes > 0 ? `- R$ ${trade.total_taxes.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}` : '-'}
                  </td>
                  <td className="px-4 py-1.5 text-center align-middle relative">
                    <div className="relative group/pdf inline-block">
                      <FileText size={18} className="text-blue-500 dark:text-blue-400 hover:text-blue-600 dark:hover:text-blue-300 cursor-help transition-colors" />
                      
                      {/* PDF Details Hover Card */}
                      <div className="invisible group-hover/pdf:visible absolute right-full top-1/2 -translate-y-1/2 mr-3 z-50 w-80 p-4 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl shadow-2xl animate-in fade-in zoom-in duration-200 origin-right transition-all">
                        <div className="flex items-center gap-2 mb-3 pb-2 border-b border-slate-100 dark:border-slate-700">
                          <Info size={14} className="text-blue-500" />
                          <span className="text-xs font-bold text-slate-800 dark:text-slate-200 uppercase tracking-tight">{t('trades.pdf_details')}</span>
                        </div>
                        
                        <div className="space-y-3 text-[11px]">
                          <div className="flex flex-col gap-1 border-b border-slate-50 dark:border-slate-700/30 pb-2">
                            <span className="text-slate-400 font-bold uppercase tracking-tighter text-[9px]">{t('upload.filename')}</span>
                            <span className="text-slate-900 dark:text-white font-medium select-all break-all text-left bg-slate-50 dark:bg-slate-900/50 p-1.5 rounded border border-slate-100 dark:border-slate-700/50" title={trade.import_filename}>
                              {trade.import_filename || '-'}
                            </span>
                          </div>
                          
                          <div className="flex justify-between gap-4">
                            <span className="text-slate-400">{t('trades.note_number')}</span>
                            <span className="text-slate-900 dark:text-white font-mono break-all text-right">{trade.import_note_number || '-'}</span>
                          </div>
                          
                          <div className="flex justify-between gap-4">
                            <span className="text-slate-400">{t('trades.broker')}</span>
                            <span className="text-slate-900 dark:text-white font-semibold text-right">{trade.import_broker_name || '-'}</span>
                          </div>
                          
                          <div className="flex justify-between gap-4">
                            <span className="text-slate-400">{t('trades.upload_date')}</span>
                            <span className="text-slate-900 dark:text-white text-right">
                              {trade.import_upload_date ? new Date(trade.import_upload_date).toLocaleString('pt-BR') : '-'}
                            </span>
                          </div>

                          
                          <div className="mt-3 pt-3 border-t border-slate-100 dark:border-slate-700 flex flex-wrap gap-1">
                            <span className="bg-slate-100 dark:bg-slate-700 px-1.5 py-0.5 rounded text-[10px] text-slate-600 dark:text-slate-400 font-mono">
                              ID: {trade.import_log_id}
                            </span>
                            <span className={`px-1.5 py-0.5 rounded text-[10px] font-bold uppercase ${
                              trade.import_status === 'completed' 
                              ? 'bg-emerald-50 dark:bg-emerald-500/10 text-emerald-600' 
                              : 'bg-amber-50 dark:bg-amber-500/10 text-amber-600'
                            }`}>
                              {t(`upload.status_labels.${trade.import_status}`, trade.import_status)}
                            </span>
                          </div>
                        </div>

                        {/* Caret pointing to the icon */}
                        <div className="absolute top-1/2 -right-1.5 -translate-y-1/2 w-3 h-3 bg-white dark:bg-slate-800 border-r border-t border-slate-200 dark:border-slate-700 rotate-45"></div>
                      </div>
                    </div>
                  </td>
                </tr>
              ))}
              {trades.length === 0 && !loading && (
                <tr>
                  <td colSpan={11} className="px-4 py-12 text-center text-slate-400 dark:text-slate-600 text-sm italic">{t('trades.no_records')}</td>
                </tr>
              )}
            </tbody>
          </table>
          <div ref={lastElementRef} className="h-4 w-full flex items-center justify-center py-8">
            {loadingMore && (
              <div className="flex items-center gap-2 text-slate-400 dark:text-slate-600 text-xs font-medium uppercase tracking-widest">
                <Loader2 size={14} className="animate-spin" />
                {t('common.loading_more', 'Loading more...')}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default TradesPage;
