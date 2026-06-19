import { exportUrl } from "../api";

export default function PortfolioLog({ rows }) {
  return (
    <div className="bg-panel border border-line rounded-lg p-5">
      <div className="flex items-center justify-between mb-3">
        <h3 className="font-display text-sm text-text">Portfolio Log</h3>
        <div className="flex gap-2">
          <a href={exportUrl("csv")}
            className="text-[11px] text-gold border border-gold/40 rounded px-2.5 py-1 hover:bg-gold/10 transition-colors">
            Export CSV
          </a>
          <a href={exportUrl("excel")}
            className="text-[11px] text-gold border border-gold/40 rounded px-2.5 py-1 hover:bg-gold/10 transition-colors">
            Export Excel
          </a>
        </div>
      </div>
      <div className="max-h-[420px] overflow-y-auto">
        <table className="w-full text-xs">
          <thead className="sticky top-0 bg-panel">
            <tr className="text-muted text-left border-b border-line">
              <th className="py-2 pr-3 font-normal">Rebalance</th>
              <th className="py-2 pr-3 font-normal">Symbol</th>
              <th className="py-2 pr-3 font-normal text-right">Weight</th>
              <th className="py-2 pr-3 font-normal text-right">Entry</th>
              <th className="py-2 pr-3 font-normal text-right">Exit</th>
              <th className="py-2 pr-3 font-normal text-right">Return</th>
            </tr>
          </thead>
          <tbody className="num">
            {rows.map((r, i) => (
              <tr key={i} className="border-b border-line/50 hover:bg-panel2">
                <td className="py-1.5 pr-3 text-muted">{r.rebalance_date}</td>
                <td className="py-1.5 pr-3 text-text">{r.symbol.replace(".NS", "")}</td>
                <td className="py-1.5 pr-3 text-right text-text">{(r.weight * 100).toFixed(1)}%</td>
                <td className="py-1.5 pr-3 text-right text-muted">{r.entry_price.toFixed(2)}</td>
                <td className="py-1.5 pr-3 text-right text-muted">{r.exit_price?.toFixed(2) ?? "—"}</td>
                <td className={`py-1.5 pr-3 text-right ${r.period_return >= 0 ? "text-gain" : "text-loss"}`}>
                  {(r.period_return * 100).toFixed(2)}%
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
