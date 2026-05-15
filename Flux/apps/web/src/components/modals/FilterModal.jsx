import { useState, useEffect } from "react";
import { X } from "lucide-react";

const CATEGORIES = [
  "Técnica de Vendas",
  "Gestão de Vendas",
  "Concorrência",
  "Persuasão",
  "Liderança",
  "Atendimento",
];

// ── Backdrop ───────────────────────────────────────────────────
function Backdrop({ onClose }) {
  return (
    <div
      className="fixed inset-0 z-40 transition-opacity duration-300"
      style={{ background: "rgba(0,0,0,0.6)" }}
      onClick={onClose}
      aria-hidden
    />
  );
}

// ── Slider de impacto customizado ──────────────────────────────
function ImpactSlider({ value, onChange }) {
  const percent = value;

  return (
    <div className="flex flex-col gap-3">
      <div className="relative flex items-center">
        {/* Track fundo */}
        <div
          className="absolute left-0 right-0 h-1 rounded-full"
          style={{ background: "rgba(255,255,255,0.1)" }}
        />
        {/* Track preenchido */}
        <div
          className="absolute left-0 h-1 rounded-full"
          style={{
            width: `${percent}%`,
            background: "#FF5B00",
          }}
        />
        {/* Input range */}
        <input
          type="range"
          min={0}
          max={100}
          value={value}
          onChange={(e) => onChange(Number(e.target.value))}
          className="relative w-full appearance-none bg-transparent cursor-pointer"
          style={{ height: "20px" }}
        />
      </div>

      {/* Labels */}
      <div className="flex justify-between text-xs">
        <span className="text-white/35">0%</span>
        <span className="font-semibold" style={{ color: "#FF5B00" }}>
          {percent}%
        </span>
        <span className="text-white/35">100%</span>
      </div>
    </div>
  );
}

// ── Select de categoria ────────────────────────────────────────
function CategorySelect({ value, onChange }) {
  return (
    <div className="relative">
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="w-full appearance-none rounded-xl px-4 py-3.5 text-sm pr-10 focus:outline-none transition-all cursor-pointer"
        style={{
          background: "rgba(255,255,255,0.05)",
          border: "1px solid rgba(255,255,255,0.08)",
          color: value ? "rgba(255,255,255,0.85)" : "rgba(255,255,255,0.3)",
        }}
      >
        <option value="" style={{ background: "#1a1a20" }}>
          Escolha um segmento
        </option>
        {CATEGORIES.map((cat) => (
          <option key={cat} value={cat} style={{ background: "#1a1a20" }}>
            {cat}
          </option>
        ))}
      </select>

      {/* Chevron custom */}
      <div className="absolute right-4 top-1/2 -translate-y-1/2 pointer-events-none">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
          <path
            d="M6 9l6 6 6-6"
            stroke="#FF5B00"
            strokeWidth="2.5"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      </div>
    </div>
  );
}

// ── Modal principal ────────────────────────────────────────────
export default function FilterModal({ isOpen, onClose, onApply, initialFilters }) {
  const [category, setCategory] = useState(initialFilters?.category ?? "");
  const [impact, setImpact] = useState(initialFilters?.impact ?? 60);

  // Sincroniza se os filtros externos mudarem
  useEffect(() => {
    if (!isOpen) return;

    const timeoutId = setTimeout(() => {
      setCategory(initialFilters?.category ?? "");
      setImpact(initialFilters?.impact ?? 60);
    }, 0);

    return () => clearTimeout(timeoutId);
  }, [isOpen, initialFilters?.category, initialFilters?.impact]);

  const handleClear = () => {
    setCategory("");
    setImpact(0);
  };

  const handleApply = () => {
    onApply({ category, impact });
    onClose();
  };

  if (!isOpen) return null;

  return (
    <>
      <Backdrop onClose={onClose} />

      {/* Bottom sheet */}
      <div
        className="fixed bottom-0 left-0 right-0 z-50 rounded-t-3xl px-5 pt-6 pb-8 flex flex-col gap-6 max-w-md mx-auto"
        style={{
          background: "#161619",
          border: "1px solid rgba(255,255,255,0.08)",
          borderBottom: "none",
        }}
      >
        {/* Header */}
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-bold" style={{ color: "#FF5B00" }}>
            Filtro
          </h2>
          <button
            onClick={onClose}
            aria-label="Fechar filtros"
            className="w-8 h-8 rounded-full flex items-center justify-center text-white/50 hover:text-white/80 transition-colors"
            style={{ background: "rgba(255,255,255,0.06)" }}
          >
            <X size={16} />
          </button>
        </div>

        {/* Categoria */}
        <div className="flex flex-col gap-3">
          <label className="text-white text-sm font-medium">Categoria</label>
          <CategorySelect value={category} onChange={setCategory} />
        </div>

        {/* Impacto */}
        <div className="flex flex-col gap-3">
          <label className="text-white text-sm font-medium">Impacto</label>
          <ImpactSlider value={impact} onChange={setImpact} />
        </div>

        {/* Ações */}
        <div className="flex items-center gap-4 mt-1">
          <button
            onClick={handleClear}
            className="text-white/50 text-sm font-semibold hover:text-white/80 transition-colors px-2"
          >
            Limpar
          </button>
          <button
            onClick={handleApply}
            className="flex-1 py-3.5 rounded-xl text-white text-sm font-bold uppercase tracking-widest transition-all active:scale-[0.98]"
            style={{ background: "#FF5B00" }}
          >
            Aplicar
          </button>
        </div>
      </div>
    </>
  );
}
