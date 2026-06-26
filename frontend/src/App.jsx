import { useEffect, useMemo, useState } from 'react';
import axios from 'axios';
import { Bar, Doughnut } from 'react-chartjs-2';
import {
  ArcElement,
  BarElement,
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  Tooltip,
} from 'chart.js';
import { Brain, Sparkles, TrendingUp, Wallet } from 'lucide-react';
import './App.css';

ChartJS.register(ArcElement, BarElement, CategoryScale, LinearScale, Legend, Tooltip);

const API_BASE = 'http://127.0.0.1:8000/api';

function App() {
  const [text, setText] = useState('Spent 1500 PKR on a professional dinner with clients last night');
  const [summary, setSummary] = useState(null);
  const [transactions, setTransactions] = useState([]);
  const [insights, setInsights] = useState([]);
  const [loading, setLoading] = useState(false);

  const token = localStorage.getItem('token');
  const authHeader = token ? { Authorization: `Bearer ${token}` } : {};

  useEffect(() => {
    const login = async () => {
      try {
        const response = await axios.post(`${API_BASE}/auth/login/`, {
          username: 'demo',
          password: 'demo12345',
        });
        localStorage.setItem('token', response.data.access);
      } catch (error) {
        console.error('Failed to authenticate demo user', error);
      }
    };
    login();
  }, []);

  useEffect(() => {
    const fetchData = async () => {
      if (!token) return;
      try {
        const [analyticsRes, transactionsRes] = await Promise.all([
          axios.get(`${API_BASE}/analytics/`, { headers: authHeader }),
          axios.get(`${API_BASE}/transactions/`, { headers: authHeader }),
        ]);
        setSummary(analyticsRes.data);
        setTransactions(transactionsRes.data);
        setInsights(analyticsRes.data.insights || []);
      } catch (error) {
        console.error('Failed to load dashboard data', error);
      }
    };
    fetchData();
  }, [token]);

  const handleParse = async () => {
    setLoading(true);
    try {
      const response = await axios.post(`${API_BASE}/create-from-text/`, { text }, { headers: authHeader });
      setTransactions((prev) => [response.data, ...prev]);
      const analyticsResponse = await axios.get(`${API_BASE}/analytics/`, { headers: authHeader });
      setSummary(analyticsResponse.data);
      setInsights(analyticsResponse.data.insights || []);
    } catch (error) {
      console.error('Failed to parse expense', error);
    } finally {
      setLoading(false);
    }
  };

  const categoryChartData = useMemo(() => {
    const labels = (summary?.by_category || []).map((item) => item.category__name);
    const values = (summary?.by_category || []).map((item) => Number(item.total));
    return {
      labels,
      datasets: [{
        data: values,
        backgroundColor: ['#8b5cf6', '#ec4899', '#06b6d4', '#f59e0b', '#10b981'],
        borderWidth: 0,
      }],
    };
  }, [summary]);

  const barChartData = useMemo(() => ({
    labels: transactions.slice(0, 5).map((item) => item.description.slice(0, 18)),
    datasets: [{
      label: 'Spend',
      data: transactions.slice(0, 5).map((item) => Number(item.amount)),
      backgroundColor: '#6366f1',
      borderRadius: 8,
    }],
  }), [transactions]);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <main className="mx-auto max-w-7xl px-6 py-10">
        <section className="grid gap-6 lg:grid-cols-[1.3fr_0.7fr]">
          <div className="rounded-3xl border border-white/10 bg-white/5 p-8 shadow-2xl shadow-purple-950/20 backdrop-blur">
            <div className="mb-6 flex items-center gap-3 text-purple-300">
              <Brain className="h-8 w-8" />
              <div>
                <p className="text-sm uppercase tracking-[0.3em] text-slate-400">AI Expense Tracker</p>
                <h1 className="text-3xl font-semibold">Natural-language expense capture with smart insights</h1>
              </div>
            </div>

            <div className="rounded-2xl border border-purple-500/20 bg-slate-900/70 p-4">
              <label className="mb-2 block text-sm text-slate-400">Describe an expense in plain English</label>
              <textarea
                value={text}
                onChange={(event) => setText(event.target.value)}
                className="min-h-24 w-full rounded-xl border border-slate-700 bg-slate-950/80 p-3 text-sm outline-none ring-0"
                placeholder="Example: Spent 1500 PKR on a professional dinner with clients last night"
              />
              <div className="mt-4 flex items-center justify-between gap-3">
                <p className="text-sm text-slate-500">The local ML classifier infers the category and amount in real time.</p>
                <button
                  onClick={handleParse}
                  className="rounded-xl bg-purple-600 px-4 py-2 text-sm font-semibold transition hover:bg-purple-500"
                >
                  {loading ? 'Processing…' : 'Capture Expense'}
                </button>
              </div>
            </div>

            <div className="mt-6 grid gap-4 md:grid-cols-3">
              <div className="rounded-2xl border border-emerald-500/20 bg-emerald-500/10 p-4">
                <div className="flex items-center gap-2 text-emerald-300"><Wallet className="h-5 w-5" /> Spend</div>
                <p className="mt-3 text-2xl font-semibold">{summary ? `PKR ${Number(summary.total_spend || 0).toLocaleString()}` : '—'}</p>
              </div>
              <div className="rounded-2xl border border-sky-500/20 bg-sky-500/10 p-4">
                <div className="flex items-center gap-2 text-sky-300"><TrendingUp className="h-5 w-5" /> Forecast</div>
                <p className="mt-3 text-2xl font-semibold">Savings target: 20%</p>
              </div>
              <div className="rounded-2xl border border-amber-500/20 bg-amber-500/10 p-4">
                <div className="flex items-center gap-2 text-amber-300"><Sparkles className="h-5 w-5" /> Advisor</div>
                <p className="mt-3 text-sm">{insights[0]?.summary || 'AI insights will appear here.'}</p>
              </div>
            </div>
          </div>

          <div className="rounded-3xl border border-white/10 bg-white/5 p-6 shadow-2xl shadow-cyan-950/20 backdrop-blur">
            <h2 className="text-xl font-semibold">Spend by category</h2>
            <div className="mt-6 h-64">
              <Doughnut data={categoryChartData} options={{ maintainAspectRatio: false }} />
            </div>
          </div>
        </section>

        <section className="mt-8 grid gap-6 lg:grid-cols-[0.95fr_1.05fr]">
          <div className="rounded-3xl border border-white/10 bg-white/5 p-6">
            <h2 className="text-xl font-semibold">AI guidance</h2>
            <div className="mt-4 space-y-3">
              {insights.map((item, index) => (
                <div key={`${item.title}-${index}`} className="rounded-2xl border border-slate-800 bg-slate-900/60 p-4">
                  <p className="font-medium text-white">{item.title}</p>
                  <p className="mt-1 text-sm text-slate-400">{item.summary}</p>
                </div>
              ))}
            </div>
          </div>

          <div className="rounded-3xl border border-white/10 bg-white/5 p-6">
            <h2 className="text-xl font-semibold">Recent transactions</h2>
            <div className="mt-6 h-64">
              <Bar data={barChartData} options={{ maintainAspectRatio: false }} />
            </div>
            <div className="mt-6 space-y-2">
              {transactions.slice(0, 5).map((transaction) => (
                <div key={transaction.id} className="flex items-center justify-between rounded-2xl border border-slate-800 bg-slate-900/60 px-3 py-2 text-sm">
                  <span>{transaction.description}</span>
                  <span className="font-semibold text-purple-300">PKR {Number(transaction.amount).toLocaleString()}</span>
                </div>
              ))}
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}

export default App;
