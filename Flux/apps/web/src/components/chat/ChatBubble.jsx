import { useState } from "react";
import { Sparkles, Copy, ThumbsUp, ThumbsDown, RefreshCw, Check } from "lucide-react";

export function ChatBubble({ role, content, onRegenerate, timestamp = "22 minutes" }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  if (role === "assistant") {
    return (
      <div className="flex flex-col gap-1.5 max-w-[85%]">
        <Sparkles size={16} className="text-violet-500" />
        
        {/* Balão da IA */}
        <div 
          className="rounded-2xl rounded-tl-sm px-4 py-3 text-white text-sm leading-relaxed"
          style={{
            background: "#241a11", // Ajustado para o bg que você mencionou
            border: "1px solid rgba(255,255,255,0.08)",
          }}
        >
          {content}
        </div>

        {/* Barra de ações da IA */}
        <div className="flex items-center gap-3 mt-0.5 px-1 text-white/40">
          <button 
            onClick={handleCopy}
            className="hover:text-white/80 transition-colors p-1 rounded-md hover:bg-white/5"
            title="Copiar mensagem"
          >
            {copied ? <Check size={14} className="text-green-400" /> : <Copy size={14} />}
          </button>
          
          <button 
            className="hover:text-white/80 transition-colors p-1 rounded-md hover:bg-white/5"
            title="Gostei"
          >
            <ThumbsUp size={14} />
          </button>
          
          <button 
            className="hover:text-white/80 transition-colors p-1 rounded-md hover:bg-white/5"
            title="Não gostei"
          >
            <ThumbsDown size={14} />
          </button>
          
          <button 
            onClick={onRegenerate}
            className="hover:text-white/80 transition-colors p-1 rounded-md hover:bg-white/5"
            title="Gerar nova resposta"
          >
            <RefreshCw size={14} />
          </button>

          <span className="text-[11px] ml-1">{timestamp}</span>
        </div>
      </div>
    );
  }

  // Balão do Usuário
  return (
    <div className="flex justify-end">
      <div 
        className="rounded-2xl rounded-tr-sm px-4 py-3 text-white text-sm leading-relaxed max-w-[80%]"
        style={{
          background: "rgba(60,55,55,0.7)",
          border: "1px solid rgba(255,255,255,0.06)",
        }}
      >
        {content}
      </div>
    </div>
  );
}

// Typing Indicator (mantido para não quebrar seu código)
export function TypingIndicator() {
  return (
    <div className="flex flex-col gap-1.5 max-w-[85%]">
      <Sparkles size={16} className="text-violet-500" />
      <div 
        className="rounded-2xl rounded-tl-sm px-4 py-3 flex items-center gap-1.5"
        style={{
          background: "#241a11",
          border: "1px solid rgba(255,255,255,0.08)",
        }}
      >
        {[0, 1, 2].map((i) => (
          <span 
            key={i} 
            className="w-1.5 h-1.5 rounded-full bg-white/40 animate-bounce" 
            style={{ animationDelay: `${i * 0.15}s` }} 
          />
        ))}
      </div>
    </div>
  );
}