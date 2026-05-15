import { Card } from "../ui/Card";
import { OrangeAreaChart } from "../ui/OrangeAreaChart";

export function InteractionsCard({ interactions, chartData }) {
  return (
    <Card>
      <div className="flex items-center gap-1.5 mb-1">
        <svg width="13" height="13" viewBox="0 0 24 24" fill="none" className="text-violet-500">
          <path d="M3 12h4l3-9 4 18 3-9h4" stroke="#FF5B00" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
        </svg>
        <span className="text-white/40 text-[10px] uppercase tracking-widest font-medium">
          Interações
        </span>
      </div>
      <p className="text-white text-3xl font-bold mb-2">
        {interactions}
      </p>
      <OrangeAreaChart data={chartData} height={60} />
    </Card>
  );
}