// ── ImpactBadge ───────────────────────────────────────────────
export function ImpactBadge({ value }) {
  return (
    <span
      className="text-[11px] font-bold px-3 py-1.5 rounded-full uppercase tracking-wide flex-shrink-0"
      style={{ background: "#FF5B00", color: "#fff" }}
    >
      Impacto {value}%
    </span>
  );
}

// ── ModalityBadge ─────────────────────────────────────────────
const modalityLabels = {
  online: "Online",
  offline: "Offline",
  hibrido: "Híbrido",
};

export function ModalityBadge({ modality }) {
  return (
    <span
      className="text-[11px] font-semibold px-3 py-1.5 rounded-full uppercase tracking-wide flex-shrink-0"
      style={{
        background: "transparent",
        border: "1px solid rgba(255,255,255,0.2)",
        color: "rgba(255,255,255,0.75)",
      }}
    >
      {modalityLabels[modality] ?? modality}
    </span>
  );
}

// ── TagBadge ──────────────────────────────────────────────────
export function TagBadge({ label }) {
  return (
    <span
      className="text-[11px] font-semibold px-3 py-1.5 rounded-full tracking-wide flex-shrink-0"
      style={{
        background: "rgba(255,91,0,0.08)",
        border: "1px solid rgba(255,91,0,0.25)",
        color: "#FF5B00",
      }}
    >
      {label}
    </span>
  );
}