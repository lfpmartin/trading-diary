import React from 'react';
import { Outlet } from 'react-router-dom';
import Sidebar from './Sidebar';

const Layout: React.FC = () => {
  return (
    <div className="flex flex-row h-screen w-full bg-slate-50 font-sans text-slate-900">
      <Sidebar />
      <main className="flex-1 flex flex-col h-full bg-white overflow-hidden shadow-sm shadow-slate-200">
        <header className="h-16 px-8 border-b border-slate-200 flex items-center justify-between bg-white z-10">
          <div className="flex items-center space-x-2">
            <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-widest">Workspace</h2>
            <span className="text-slate-200">/</span>
            <span className="text-sm font-medium text-slate-800">Primary Desk</span>
          </div>
          <div className="flex items-center gap-6">
            <span className="text-xs font-semibold text-green-600 bg-green-50 px-2 py-1 rounded-sm">Market Connected</span>
            <div className="text-xs font-mono text-slate-400">SESSION: AC-923</div>
          </div>
        </header>
        <section className="flex-1 overflow-y-auto w-full p-8 bg-[#fdfdfd]">
          <div className="max-w-6xl mx-auto animate-fade-in">
            <Outlet />
          </div>
        </section>
      </main>
    </div>
  );
};

export default Layout;
