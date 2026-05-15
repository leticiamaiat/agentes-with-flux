import { useState, useRef } from "react";
import { Mic, Send } from "lucide-react";

export default function ChatInput({ onSend, disabled }) {
  const [text, setText] = useState("");
  const inputRef = useRef(null);

  const handleSend = () => {
    if (!text.trim()) return;
    onSend(text.trim());
    setText("");
    inputRef.current?.focus();
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="flex items-center gap-3 rounded-2xl px-4 py-3 transition-all bg-white/5 border border-white/10">
      <input
        ref={inputRef}
        type="text"
        value={text}
        onChange={(e) => setText(e.target.value)}
        onKeyDown={handleKeyDown}
        placeholder="Pergunte alguma coisa"
        disabled={disabled}
        className="flex-1 bg-transparent text-white text-sm placeholder-white/25 focus:outline-none"
      />
      <button type="button" className="text-white/35 hover:text-white/70 transition-colors flex-shrink-0">
        <Mic size={20} />
      </button>
      <button
        type="button"
        onClick={handleSend}
        disabled={!text.trim() || disabled}
        className="w-9 h-9 rounded-full bg-[#0d0d10] border border-white/10 hover:border-violet-500/40 disabled:opacity-30 disabled:cursor-not-allowed flex items-center justify-center transition-all active:scale-95 flex-shrink-0"
      >
        <Send size={16} className="text-violet-500 rotate-12" />
      </button>
    </div>
  );
}