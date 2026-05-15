import { useState, useEffect, useRef } from "react";
import { X } from "lucide-react";
import { useChatStore } from "../../store/useChatStore"; // <-- Atualizado para usar o store principal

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

// ── Modal ──────────────────────────────────────────────────────
export default function NewFolderModal({ isOpen, onClose }) {
  const [name, setName] = useState("");
  const [error, setError] = useState("");
  const inputRef = useRef(null);
  
  // Puxando as funções e dados do useChatStore
  const folders = useChatStore((state) => state.folders);
  const addFolder = useChatStore((state) => state.addFolder);

  // Foca o input ao abrir
  useEffect(() => {
    if (!isOpen) return;

    const timeoutId = setTimeout(() => {
      setName("");
      setError("");
      inputRef.current?.focus();
    }, 100);

    return () => clearTimeout(timeoutId);
  }, [isOpen]);

  // Fecha no Escape
  useEffect(() => {
    if (!isOpen) return;
    const handle = (e) => e.key === "Escape" && onClose();
    document.addEventListener("keydown", handle);
    return () => document.removeEventListener("keydown", handle);
  }, [isOpen, onClose]);

  const handleApply = () => {
    setError("");
    const trimmedName = name.trim();

    if (!trimmedName) {
      setError("O nome da pasta não pode estar vazio.");
      return;
    }

    // Validação: verifica se a pasta já existe
    const folderExists = folders.some(
      (folder) => folder.name.toLowerCase() === trimmedName.toLowerCase()
    );

    if (folderExists) {
      setError("Já existe uma pasta com esse nome.");
      return;
    }

    // Adiciona a pasta usando a função do nosso useChatStore
    addFolder(trimmedName);
    onClose();
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter") handleApply();
  };

  if (!isOpen) return null;

  return (
    <>
      <Backdrop onClose={onClose} />

      <div
        className="fixed bottom-0 left-0 right-0 z-50 rounded-t-3xl px-5 pt-6 pb-10 flex flex-col gap-6 max-w-md mx-auto"
        style={{
          background: "#161619",
          border: "1px solid rgba(255,255,255,0.08)",
          borderBottom: "none",
        }}
      >
        {/* Header */}
        <div className="flex items-center justify-between">
          <h2 className="text-white text-base font-bold">Criar nova pasta</h2>
          <button
            onClick={onClose}
            aria-label="Fechar"
            className="w-8 h-8 rounded-full flex items-center justify-center text-white/50 hover:text-white/80 transition-colors"
            style={{ background: "rgba(255,255,255,0.06)" }}
          >
            <X size={16} />
          </button>
        </div>

        {/* Input */}
        <div className="flex flex-col gap-2">
          <label className="text-white/60 text-sm">Nome para pasta</label>
          <input
            ref={inputRef}
            type="text"
            value={name}
            onChange={(e) => { setName(e.target.value); setError(""); }}
            onKeyDown={handleKeyDown}
            placeholder="Escreva um nome para a pasta"
            maxLength={40}
            className="w-full rounded-xl px-4 py-3.5 text-white text-sm focus:outline-none transition-all placeholder-white/20"
            style={{
              background: "rgba(255,255,255,0.05)",
              border: `1px solid ${error ? "rgba(255,80,80,0.4)" : "rgba(255,255,255,0.08)"}`,
            }}
          />
          {error && (
            <p className="text-red-400 text-xs">{error}</p>
          )}
        </div>

        {/* Botão */}
        <button
          onClick={handleApply}
          disabled={!name.trim()}
          className="w-full py-3.5 rounded-xl text-white text-sm font-bold uppercase tracking-widest transition-all active:scale-[0.98] disabled:opacity-40 disabled:cursor-not-allowed"
          style={{ background: "#FF5B00" }}
        >
          Aplicar
        </button>
      </div>
    </>
  );
}
