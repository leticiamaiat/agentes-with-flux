import { Card } from "../ui/Card";
import { OrangeAreaChart } from "../ui/OrangeAreaChart";

export function SalesAnalysisCard({ growth, chartData }) {
  return (
    <Card>
      <div className="flex items-center justify-between mb-1">
        <span className="text-white/40 text-[10px] uppercase tracking-widest font-medium">
          Análise de Vendas
        </span>
        <span
          className="text-[10px] font-semibold px-2.5 py-1 rounded-full"
          style={{
            background: "rgba(255,91,0,0.15)",
            color: "#FF5B00",
            border: "1px solid rgba(255,91,0,0.25)",
          }}
        >
          PREVISÃO DE 7 DIAS
        </span>
      </div>
      <p className="text-white text-3xl font-bold mt-2">{growth}</p>
      <p className="text-white/35 text-xs mt-0.5 mb-3">Trajetória: Acelerada</p>
      <OrangeAreaChart data={chartData} height={100} />
    </Card>
  );
}