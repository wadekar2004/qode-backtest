import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";

export default function DrawdownChart({ data }) {
  return (
    <div className="bg-panel border border-line rounded-lg p-5">
      <div className="flex items-baseline justify-between mb-4">
        <h3 className="font-display text-sm text-text">Drawdown</h3>
        <p className="text-[11px] text-muted font-mono">peak-to-trough decline</p>
      </div>
      <ResponsiveContainer width="100%" height={160}>
        <AreaChart data={data} margin={{ top: 5, right: 10, left: 0, bottom: 0 }}>
          <defs>
            <linearGradient id="lossFill" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#E5484D" stopOpacity={0.05} />
              <stop offset="100%" stopColor="#E5484D" stopOpacity={0.4} />
            </linearGradient>
          </defs>
          <CartesianGrid stroke="#232B33" strokeDasharray="2 4" vertical={false} />
          <XAxis dataKey="date" stroke="#6B7684" fontSize={10} fontFamily="JetBrains Mono"
            tickFormatter={(d) => d?.slice(0, 7)} minTickGap={40} />
          <YAxis stroke="#6B7684" fontSize={10} fontFamily="JetBrains Mono"
            tickFormatter={(v) => `${v.toFixed(0)}%`} width={45} />
          <Tooltip
            contentStyle={{ background: "#161C23", border: "1px solid #232B33", borderRadius: 6, fontSize: 12 }}
            labelStyle={{ color: "#6B7684" }}
            formatter={(v) => [`${v.toFixed(2)}%`, "Drawdown"]}
          />
          <Area type="monotone" dataKey="drawdown_pct" stroke="#E5484D" strokeWidth={1.5} fill="url(#lossFill)" dot={false} />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
