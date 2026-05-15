import { AreaChart, Area, XAxis, Tooltip, ResponsiveContainer } from "recharts";

export function OrangeAreaChart({ data, height = 80 }) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <AreaChart data={data} margin={{ top: 4, right: 10, left: 10, bottom: 0 }}>
        <defs>
          <linearGradient id="orangeGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#FF5B00" stopOpacity={0.5} />
            <stop offset="100%" stopColor="#FF5B00" stopOpacity={0} />
          </linearGradient>
        </defs>
        <XAxis
          dataKey="d"
          tickFormatter={(string) => string.charAt(0)} // Transforma "Seg" em "S", "Qua" em "Q", etc.
          tick={{ fill: "rgba(255,255,255,0.3)", fontSize: 11 }}
          axisLine={false}
          tickLine={false}
          interval="preserveStartEnd"
        />
        <Tooltip
          contentStyle={{
            background: "#1a1a20",
            border: "1px solid rgba(255,91,0,0.3)",
            borderRadius: 8,
            color: "#fff",
            fontSize: 12,
          }}
          itemStyle={{ color: "#FF5B00" }}
          cursor={{ stroke: "rgba(255,91,0,0.3)" }}
        />
        <Area
          type="monotone"
          dataKey="v"
          stroke="#FF5B00"
          strokeWidth={2}
          fill="url(#orangeGrad)"
          dot={false}
        />
      </AreaChart>
    </ResponsiveContainer>
  );
}
