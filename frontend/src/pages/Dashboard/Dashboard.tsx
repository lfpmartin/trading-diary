import React, { useState, useEffect } from 'react';
import { getTrades } from '../../services/api';
import { UnifiedTrade } from '../../types/trades';

const Dashboard: React.FC = () => {
  const [trades, setTrades] = useState<UnifiedTrade[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchTrades = async () => {
      try {
        const data = await getTrades();
        setTrades(data);
      } catch (error) {
        console.error('Error fetching trades:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchTrades();
  }, []);

  const totalPnL = trades.reduce((sum, trade) => sum + (trade.value || 0), 0);
  const totalTrades = trades.length;

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
      </header>

      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="px-4 py-5 sm:p-6">
            <dt className="text-sm font-medium text-gray-500 truncate">Total P&L</dt>
            <dd className="mt-1 text-3xl font-semibold text-gray-900">
              R$ {totalPnL.toFixed(2)}
            </dd>
          </div>
        </div>

        <div className="bg-white overflow-hidden shadow rounded-lg">
          <div className="px-4 py-5 sm:p-6">
            <dt className="text-sm font-medium text-gray-500 truncate">Total Trades</dt>
            <dd className="mt-1 text-3xl font-semibold text-gray-900">{totalTrades}</dd>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;