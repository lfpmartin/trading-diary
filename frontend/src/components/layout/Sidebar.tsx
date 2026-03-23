import React from 'react';
import { NavLink } from 'react-router-dom';
import { useTranslation } from 'react-i18next';

const Sidebar: React.FC = () => {
  const { t } = useTranslation();
  
  const menuItems = [
    { name: t('sidebar.upload'), path: '/upload' },
    { name: t('sidebar.registry'), path: '/trades' },
  ];

  return (
    <aside className="w-64 bg-slate-50 border-r border-slate-200 flex flex-col h-full shadow-sm">
      <div className="p-6 border-b border-slate-200">
        <h1 className="text-xl font-bold text-slate-900 tracking-tight">TRADING DIARY</h1>
        <p className="text-[10px] text-slate-400 font-medium tracking-widest mt-1 uppercase">Finance Ops</p>
      </div>
      <nav className="flex-1 p-4 space-y-1">
        {menuItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) =>
              `flex items-center px-4 py-3 text-sm font-medium rounded-md transition-all duration-200 ${
                isActive
                  ? 'bg-slate-900 text-white shadow-sm'
                  : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
              }`
            }
          >
            {item.name}
          </NavLink>
        ))}
      </nav>
      <div className="p-4 border-t border-slate-200 bg-slate-50/50">
        <div className="flex items-center space-x-3 px-2">
          <div className="w-8 h-8 rounded-full bg-slate-200 flex items-center justify-center text-xs font-bold text-slate-500">
            FD
          </div>
          <div>
            <p className="text-xs font-semibold text-slate-900">Felipe D.</p>
            <p className="text-[10px] text-slate-400">Trading Desk</p>
          </div>
        </div>
      </div>
    </aside>
  );
};

export default Sidebar;
