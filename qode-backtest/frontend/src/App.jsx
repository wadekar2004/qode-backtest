import { useState } from "react";
import ConfigPanel from "./components/ConfigPanel";
import EquityCurve from "./components/EquityCurve";
import DrawdownChart from "./components/DrawdownChart";
import MetricsRow from "./components/MetricsCard";
import TopWinnersLosers from "./components/TopWinnersLosers";
import PortfolioLog from "./components/PortfolioLog";
import { runBacktest } from "./api";

const DEFAULT_CONFIG = {
  start_date: "2019-01-01",
  end_date: "2023-12-31",
  rebalance_freq: "quarterly",
  portfolio_size: 15,
  position_sizing: "equal",
  sizing_metric: "roce",
  initial_capital: 1000000,
  filters: [
    { metric: "market_cap", operator: "gt", value: 1000, value2: null },
    { metric: "pat", operator: "gt", value: 0, value2: null },
  ],
  ranking: [{ metric: "roce", direction: "desc", weight: 1 }],
};

export default function App() {
  const [config, setConfig] = useState(DEFAULT_CONFIG);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleRun = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await runBacktest(config);
      setResult(data);
    } catch (e) {
      setError(e?.response?.data?.detail || "Backtest failed. Check the backend logs.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen bg-ink">
      <ConfigPanel config={config} setConfig={setConfig} onRun={handleRun} loading={loading} />

      <main className="flex-1 px-8 py-6 space-y-5">
        {!result && !loading && (
          <div className="h-[70vh] flex flex-col items-center justify-center text-center">
            <p className="font-display text-2xl text-text mb-2">Configure a strategy, then run it.</p>
            <p className="text-muted text-sm max-w-md">
              Set your filters, ranking logic, and position sizing on the left — results, equity curve,
              and portfolio logs will render here.
            </p>
          </div>
        )}

        {error && (
          <div className="bg-loss/10 border border-loss/40 text-loss text-sm rounded-lg px-4 py-3">
            {error}
          </div>
        )}

        {loading && (
          <div className="h-[70vh] flex items-center justify-center">
            <p className="text-gold font-mono text-sm animate-pulse">Running backtest…</p>
          </div>
        )}

        {result && !loading && (
          <>
            <MetricsRow metrics={result.metrics} />
            <EquityCurve data={result.equity_curve} />
            <DrawdownChart data={result.drawdown_curve} />
            <TopWinnersLosers winners={result.top_winners} losers={result.top_losers} />
            <PortfolioLog rows={result.portfolio_log} />
          </>
        )}
      </main>
    </div>
  );
}
