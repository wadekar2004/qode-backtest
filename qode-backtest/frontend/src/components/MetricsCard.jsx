function Tile({ label, value, accent }) {
  return (
    <div className="bg-panel border border-line rounded-lg px-4 py-3 flex-1 min-w-[120px]">
      <p className="text-[10px] uppercase tracking-[0.14em] text-muted mb-1.5">{label}</p>
      <p className={`num text-xl font-medium ${accent || "text-text"}`}>{value}</p>
    </div>
  );
}

const pct = (v) => (v === null || v === undefined ? "—" : `${(v * 100).toFixed(2)}%`);
const pctRaw = (v) => (v === null || v === undefined ? "—" : `${v.toFixed(2)}%`);

export default function MetricsRow({ metrics }) {
  if (!metrics) return null;
  const tone = (v) => (v > 0 ? "text-gain" : v < 0 ? "text-loss" : "text-text");

  return (
    <div className="flex gap-3 flex-wrap">
      <Tile label="CAGR" value={pct(metrics.cagr)} accent={tone(metrics.cagr)} />
      <Tile label="Total Return" value={pctRaw(metrics.total_return_pct)} accent={tone(metrics.total_return_pct)} />
      <Tile label="Sharpe Ratio" value={metrics.sharpe_ratio?.toFixed(2)} accent={tone(metrics.sharpe_ratio)} />
      <Tile label="Max Drawdown" value={pctRaw(metrics.max_drawdown_pct)} accent="text-loss" />
      <Tile label="Volatility (ann.)" value={pct(metrics.annualized_volatility)} />
      <Tile label="Win Rate" value={pctRaw(metrics.win_rate_pct)} />
      <Tile label="Rebalances" value={metrics.num_rebalances} />
      <Tile label="Alpha vs NIFTY" value={metrics.alpha != null ? pct(metrics.alpha) : "—"} accent={tone(metrics.alpha)} />
    </div>
  );
}
