import React from 'react';
import { BrowserRouter, Routes, Route, Navigate, Link, useLocation } from 'react-router-dom';
import { ThemeProvider, useTheme } from './context/ThemeContext';
import { useTranslation } from 'react-i18next';
import './i18n/config';

import TradesPage from './pages/Trades/TradesPage';
import UploadPage from './pages/Upload/UploadPage';
import NotesPage from './pages/Upload/NotesPage';
import { Sun, Moon, Globe, BarChart2, Upload, Database, X, ClipboardList, ChevronDown, ChevronRight, Layers, LineChart, Target, PieChart } from 'lucide-react';
import { clearDatabase } from './services/api';

const Sidebar = () => {
  const location = useLocation();
  const { theme, toggleTheme } = useTheme();
  const { t, i18n } = useTranslation();
  const [tradesOpen, setTradesOpen] = React.useState(true);

  const toggleLanguage = () => {
    const next = i18n.language.startsWith('pt') ? 'en' : 'pt';
    i18n.changeLanguage(next);
  };

  const handleClearDatabase = async () => {
    try {
      await clearDatabase();
      window.location.reload();
    } catch (error) {
      console.error('Error clearing database:', error);
    }
  };

  const navItems = [
    { path: '/upload', label: t('sidebar.upload'), icon: Upload },
    { path: '/notes', label: t('sidebar.notes'), icon: ClipboardList },
    { path: '/trades', label: t('sidebar.registry'), icon: BarChart2 },
  ];

  const tradeSubItems = [
    { path: '/trades/bmf', label: t('sidebar.bmf'), icon: Layers },
    { path: '/trades/options', label: t('sidebar.options'), icon: LineChart },
    { path: '/trades/spot', label: t('sidebar.spot'), icon: Target },
  ];

  const isSubTradePath = tradeSubItems.some(item => location.pathname === item.path);

  return (
    <div className="w-64 border-r border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 flex flex-col transition-colors">
      <div className="p-8">
        <h1 className="text-xl font-bold text-slate-900 dark:text-white tracking-tighter">TRADING DIARY</h1>
        <p className="text-[10px] font-bold text-slate-400 dark:text-slate-500 uppercase tracking-widest mt-1">FINANCE OPS</p>
      </div>
      
      <nav className="flex-1 px-4 space-y-1">
        {navItems.map((item) => (
          <Link
            key={item.path}
            to={item.path}
            className={`flex items-center gap-3 px-4 py-3 rounded-md text-xs font-bold uppercase tracking-widest transition-all ${
              location.pathname === item.path
                ? 'bg-slate-900 dark:bg-white text-white dark:text-slate-900 shadow-lg shadow-slate-900/10 dark:shadow-white/5'
                : 'text-slate-500 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800 hover:text-slate-900 dark:hover:text-white'
            }`}
          >
            <item.icon size={14} />
            {item.label}
          </Link>
        ))}

        {/* Trades Drilldown Section */}
        <div>
          <button
            onClick={() => setTradesOpen(!tradesOpen)}
            className={`w-full cursor-pointer flex items-center justify-between px-4 py-3 rounded-md text-xs font-bold uppercase tracking-widest transition-all ${
              isSubTradePath
                ? 'bg-slate-100 dark:bg-slate-800 text-slate-900 dark:text-white'
                : 'text-slate-500 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800 hover:text-slate-900 dark:hover:text-white'
            }`}
          >
            <div className="flex items-center gap-3">
              <PieChart size={14} />
              {t('sidebar.trades')}
            </div>
            {tradesOpen ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
          </button>
          
          {tradesOpen && (
            <div className="mt-1 space-y-1">
              {tradeSubItems.map((item) => (
                <Link
                  key={item.path}
                  to={item.path}
                  className={`flex items-center gap-3 px-8 py-3 rounded-md text-[11px] font-bold uppercase tracking-widest transition-all whitespace-nowrap ${
                    location.pathname === item.path
                      ? 'bg-slate-900 dark:bg-white text-white dark:text-slate-900 shadow-lg shadow-slate-900/10 dark:shadow-white/5'
                      : 'text-slate-500 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800 hover:text-slate-900 dark:hover:text-white'
                  }`}
                >
                  <item.icon size={14} />
                  {item.label}
                </Link>
              ))}
            </div>
          )}
        </div>
      </nav>

      <div className="p-4 border-t border-slate-100 dark:border-slate-800 space-y-4">
        <div className="flex items-center justify-between px-2">
          <button 
            onClick={toggleTheme}
            className="p-2 text-slate-400 hover:text-slate-900 dark:hover:text-white transition-colors"
            title="Toggle theme"
          >
            {theme === 'light' ? <Moon size={18} /> : <Sun size={18} />}
          </button>
          <button 
            onClick={handleClearDatabase}
            className="p-2 text-slate-400 hover:text-red-600 dark:hover:text-red-400 transition-colors relative group"
            title="Clear all data"
          >
            <div className="relative">
              <Database size={18} />
              <X size={10} className="absolute -top-1 -right-1 text-red-500 font-bold" strokeWidth={4} />
            </div>
          </button>
          <button 
            onClick={toggleLanguage}
            className="flex items-center gap-2 p-2 text-[10px] font-bold text-slate-400 hover:text-slate-900 dark:hover:text-white uppercase tracking-widest transition-colors"
            title="Change language"
          >
            <Globe size={18} />
            {i18n.language.startsWith('pt') ? 'PT' : 'EN'}
          </button>
        </div>

        <div className="flex items-center gap-3 p-3 bg-slate-50 dark:bg-slate-800/50 rounded-lg">
          <div className="w-8 h-8 rounded-full bg-slate-200 dark:bg-slate-700 flex items-center justify-center text-[11px] font-bold text-slate-600 dark:text-slate-300">FD</div>
          <div className="flex-1 overflow-hidden text-[11px]">
            <p className="font-bold text-slate-900 dark:text-white truncate">Felipe D.</p>
            <p className="text-slate-400 dark:text-slate-500 truncate">Trading Desk</p>
          </div>
        </div>
      </div>
    </div>
  );
};

const TopBar = () => {
  const { t } = useTranslation();
  return (
    <div className="h-16 border-b border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 flex items-center justify-between px-8 transition-colors">
      <div className="flex items-center gap-2 text-[11px] font-bold text-slate-400 dark:text-slate-500 uppercase tracking-widest">
        <span>WORKSPACE</span>
        <span className="text-slate-200 dark:text-slate-800">/</span>
        <span className="text-slate-600 dark:text-slate-300">Primary Desk</span>
      </div>
      <div className="flex items-center gap-6">
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-emerald-500 shadow-sm shadow-emerald-500/20"></div>
          <span className="text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-widest">{t('sidebar.market_connected')}</span>
        </div>
        <div className="text-[10px] font-bold text-slate-400 dark:text-slate-500 uppercase tracking-widest">
          {t('sidebar.session')}: <span className="text-slate-900 dark:text-white">AC-923</span>
        </div>
      </div>
    </div>
  );
};

const Layout = ({ children }: { children: React.ReactNode }) => (
  <div className="flex h-screen bg-slate-50 dark:bg-slate-950 font-sans tracking-tight transition-colors">
    <Sidebar />
    <div className="flex-1 flex flex-col overflow-hidden">
      <TopBar />
      <main className="flex-1 overflow-y-auto p-8 relative">
        <div className="max-w-6xl mx-auto h-full">
          {children}
        </div>
      </main>
    </div>
  </div>
);

const AppRoutes = () => (
  <Routes>
    <Route path="/" element={<Navigate to="/trades" replace />} />
    <Route path="/trades" element={<Layout><TradesPage /></Layout>} />
    <Route path="/trades/:type" element={<Layout><TradesPage /></Layout>} />
    <Route path="/upload" element={<Layout><UploadPage /></Layout>} />
    <Route path="/notes" element={<Layout><NotesPage /></Layout>} />
  </Routes>
);

const App = () => (
  <ThemeProvider>
    <BrowserRouter>
      <AppRoutes />
    </BrowserRouter>
  </ThemeProvider>
);

export default App;
