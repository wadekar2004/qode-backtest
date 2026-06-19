import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Line, ComposedChart, Legend } from "recharts";

const fmtINR = (v) =>
  v >= 1e7 ? `₹${(v / 1e7).toFixed(2)}Cr` : v >= 1e5 ? `₹${(v / 1e5).toFixed(2)}L` : `₹${Math.round(v).toLocaleString("en-IN")}`;

export default function EquityCurve({ data, rebalanceDates = [] }) {
  return (
    <div className="bg-panel border border-line rounded-lg p-5">
      <div className="flex items-baseline justify-between mb-4">
        <h3 className="font-display text-sm text-text">Equity Curve</h3>
        <p className="text-[11px] text-muted font-mono">strategy vs NIFTY 50</p>
      </div>
      <ResponsiveContainer width="100%" height={300}>
        <ComposedChart data={data} margin={{ top: 5, right: 10, left: 0, bottom: 0 }}>
          <defs>
            <linearGradient id="goldFill" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#D9A441" stopOpacity={0.35} />
              <stop offset="100%" stopColor="#D9A441" stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid stroke="#232B33" strokeDasharray="2 4" vertical={false} />
          <XAxis dataKey="date" stroke="#6B7684" fontSize={10} fontFamily="JetBrains Mono"
            tickFormatter={(d) => d?.slice(0, 7)} minTickGap={40} />
          <YAxis stroke="#6B7684" fontSize={10} fontFamily="JetBrains Mono" tickFormatter={fmtINR} width={70} />
          <Tooltip
            contentStyle={{ background: "#161C23", border: "1px solid #232B33", borderRadius: 6, fontSize: 12 }}
            labelStyle={{ color: "#6B7684" }}
            formatter={(v, name) => [fmtINR(v), name === "portfolio_value" ? "Strategy" : "NIFTY 50"]}
          />
          <Area type="monotone" dataKey="portfolio_value" stroke="#D9A441" strokeWidth={2}
            fill="url(#goldFill)" name="portfolio_value" dot={false} />
          <Line type="monotone" dataKey="benchmark_value" stroke="#6B7684" strokeWidth={1.5}
            strokeDasharray="4 3" dot={false} name="benchmark_value" />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}
