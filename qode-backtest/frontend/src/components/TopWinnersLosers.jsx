function Row({ item, positive }) {
  const width = Math.min(100, Math.abs(item.period_return_pct) * 2.5);
  return (
    <div className="flex items-center gap-3 py-1.5">
      <div className="w-[110px] truncate">
        <p className="text-xs text-text">{item.symbol.replace(".NS", "")}</p>
      </div>
      <div className="flex-1 h-1.5 bg-panel2 rounded overflow-hidden">
        <div className={`h-full ${positive ? "bg-gain" : "bg-loss"}`} style={{ width: `${width}%` }} />
      </div>
      <p className={`num text-xs w-[64px] text-right ${positive ? "text-gain" : "text-loss"}`}>
        {item.period_return_pct.toFixed(2)}%
      </p>
    </div>
  );
}

export default function TopWinnersLosers({ winners, losers }) {
  return (
    <div className="grid grid-cols-2 gap-4">
      <div className="bg-panel border border-line rounded-lg p-5">
        <h3 className="font-display text-sm text-text mb-3">Top Winners <span className="text-muted text-[11px] font-mono">(avg per-period return)</span></h3>
        {winners.map((w) => <Row key={w.symbol} item={w} positive />)}
      </div>
      <div className="bg-panel border border-line rounded-lg p-5">
        <h3 className="font-display text-sm text-text mb-3">Top Losers <span className="text-muted text-[11px] font-mono">(avg per-period return)</span></h3>
        {losers.map((l) => <Row key={l.symbol} item={l} />)}
      </div>
    </div>
  );
}
