import { useState } from "react";

const METRICS = [
  { value: "market_cap", label: "Market Cap (₹ Cr)" },
  { value: "roce", label: "ROCE (%)" },
  { value: "roe", label: "ROE (%)" },
  { value: "pe", label: "P/E" },
  { value: "pb", label: "P/B" },
  { value: "pat", label: "PAT (₹ Cr)" },
  { value: "revenue", label: "Revenue (₹ Cr)" },
  { value: "debt_to_equity", label: "Debt / Equity" },
  { value: "eps", label: "EPS" },
];

const OPERATORS = [
  { value: "gt", label: ">" },
  { value: "gte", label: "\u2265" },
  { value: "lt", label: "<" },
  { value: "lte", label: "\u2264" },
  { value: "between", label: "between" },
];

function Section({ eyebrow, title, children }) {
  return (
    <div className="border-b border-line pb-5 mb-5">
      <p className="text-[10px] uppercase tracking-[0.18em] text-gold font-mono mb-1">{eyebrow}</p>
      <h3 className="text-sm font-display font-medium text-text mb-3">{title}</h3>
      {children}
    </div>
  );
}

function FieldLabel({ children }) {
  return <label className="block text-[11px] text-muted mb-1.5">{children}</label>;
}

const inputCls =
  "w-full bg-panel2 border border-line rounded px-2.5 py-1.5 text-sm text-text num focus:border-gold transition-colors";

export default function ConfigPanel({ config, setConfig, onRun, loading }) {
  const update = (patch) => setConfig((c) => ({ ...c, ...patch }));

  const addFilter = () =>
    update({ filters: [...config.filters, { metric: "market_cap", operator: "gt", value: 1000, value2: null }] });
  const updateFilter = (i, patch) => {
    const filters = [...config.filters];
    filters[i] = { ...filters[i], ...patch };
    update({ filters });
  };
  const removeFilter = (i) => update({ filters: config.filters.filter((_, idx) => idx !== i) });

  const addRank = () =>
    update({ ranking: [...config.ranking, { metric: "roce", direction: "desc", weight: 1 }] });
  const updateRank = (i, patch) => {
    const ranking = [...config.ranking];
    ranking[i] = { ...ranking[i], ...patch };
    update({ ranking });
  };
  const removeRank = (i) => update({ ranking: config.ranking.filter((_, idx) => idx !== i) });

  return (
    <div className="w-[340px] shrink-0 h-screen overflow-y-auto bg-panel border-r border-line px-5 py-6 sticky top-0">
      <div className="mb-7">
        <div className="flex items-baseline gap-2">
          <span className="text-gold font-display font-bold text-lg">QODE</span>
          <span className="text-muted text-[11px] font-mono tracking-wide">/ backtest terminal</span>
        </div>
        <p className="text-[11px] text-muted mt-1">Fundamental equity strategy builder</p>
      </div>

      <Section eyebrow="01 — Universe & Horizon" title="Backtest window">
        <div className="grid grid-cols-2 gap-3">
          <div>
            <FieldLabel>Start date</FieldLabel>
            <input type="date" className={inputCls} value={config.start_date}
              onChange={(e) => update({ start_date: e.target.value })} />
          </div>
          <div>
            <FieldLabel>End date</FieldLabel>
            <input type="date" className={inputCls} value={config.end_date}
              onChange={(e) => update({ end_date: e.target.value })} />
          </div>
        </div>
        <div className="mt-3">
          <FieldLabel>Rebalance frequency</FieldLabel>
          <select className={inputCls} value={config.rebalance_freq}
            onChange={(e) => update({ rebalance_freq: e.target.value })}>
            <option value="monthly">Monthly</option>
            <option value="quarterly">Quarterly</option>
            <option value="yearly">Yearly</option>
          </select>
        </div>
        <div className="grid grid-cols-2 gap-3 mt-3">
          <div>
            <FieldLabel>Portfolio size</FieldLabel>
            <input type="number" min={1} max={100} className={inputCls} value={config.portfolio_size}
              onChange={(e) => update({ portfolio_size: Number(e.target.value) })} />
          </div>
          <div>
            <FieldLabel>Initial capital (₹)</FieldLabel>
            <input type="number" className={inputCls} value={config.initial_capital}
              onChange={(e) => update({ initial_capital: Number(e.target.value) })} />
          </div>
        </div>
      </Section>

      <Section eyebrow="02 — Universe Filters" title="Applied once, used every rebalance">
        {config.filters.map((f, i) => (
          <div key={i} className="flex gap-1.5 mb-2 items-center">
            <select className={inputCls + " flex-1"} value={f.metric}
              onChange={(e) => updateFilter(i, { metric: e.target.value })}>
              {METRICS.map((m) => <option key={m.value} value={m.value}>{m.label}</option>)}
            </select>
            <select className={inputCls + " w-[78px]"} value={f.operator}
              onChange={(e) => updateFilter(i, { operator: e.target.value })}>
              {OPERATORS.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
            </select>
            <input type="number" className={inputCls + " w-[70px]"} value={f.value}
              onChange={(e) => updateFilter(i, { value: Number(e.target.value) })} />
            {f.operator === "between" && (
              <input type="number" className={inputCls + " w-[70px]"} value={f.value2 ?? ""}
                placeholder="to" onChange={(e) => updateFilter(i, { value2: Number(e.target.value) })} />
            )}
            <button onClick={() => removeFilter(i)} className="text-muted hover:text-loss px-1 text-sm">×</button>
          </div>
        ))}
        <button onClick={addFilter}
          className="text-[11px] text-gold border border-gold/40 rounded px-2 py-1 hover:bg-gold/10 transition-colors mt-1">
          + add filter
        </button>
      </Section>

      <Section eyebrow="03 — Ranking" title="Single or composite (averaged ranks)">
        {config.ranking.map((r, i) => (
          <div key={i} className="flex gap-1.5 mb-2 items-center">
            <select className={inputCls + " flex-1"} value={r.metric}
              onChange={(e) => updateRank(i, { metric: e.target.value })}>
              {METRICS.map((m) => <option key={m.value} value={m.value}>{m.label}</option>)}
            </select>
            <select className={inputCls + " w-[90px]"} value={r.direction}
              onChange={(e) => updateRank(i, { direction: e.target.value })}>
              <option value="desc">High→Low</option>
              <option value="asc">Low→High</option>
            </select>
            <input type="number" step="0.1" className={inputCls + " w-[58px]"} value={r.weight}
              title="weight" onChange={(e) => updateRank(i, { weight: Number(e.target.value) })} />
            <button onClick={() => removeRank(i)} className="text-muted hover:text-loss px-1 text-sm">×</button>
          </div>
        ))}
        <button onClick={addRank}
          className="text-[11px] text-gold border border-gold/40 rounded px-2 py-1 hover:bg-gold/10 transition-colors mt-1">
          + add ranking metric
        </button>
      </Section>

      <Section eyebrow="04 — Position Sizing" title="How capital is allocated">
        <select className={inputCls} value={config.position_sizing}
          onChange={(e) => update({ position_sizing: e.target.value })}>
          <option value="equal">Equal-weighted</option>
          <option value="market_cap">Market cap-weighted</option>
          <option value="metric">Metric-weighted</option>
        </select>
        {config.position_sizing === "metric" && (
          <div className="mt-2">
            <FieldLabel>Sizing metric</FieldLabel>
            <select className={inputCls} value={config.sizing_metric || "roce"}
              onChange={(e) => update({ sizing_metric: e.target.value })}>
              {METRICS.map((m) => <option key={m.value} value={m.value}>{m.label}</option>)}
            </select>
          </div>
        )}
      </Section>

      <button onClick={onRun} disabled={loading}
        className="w-full bg-gold text-ink font-display font-semibold text-sm rounded py-2.5 hover:brightness-110 transition disabled:opacity-50 disabled:cursor-not-allowed">
        {loading ? "Running backtest…" : "Run backtest"}
      </button>
    </div>
  );
}
