import { useState, useRef, useEffect } from "react";
import { Plus, MoreVertical } from "lucide-react";
import { useChatStore } from "../store/useChatStore";
import ChatActionsMenu from "../components/modals/ChatActionsMenu";
import ChatInput from "../components/chat/ChatInput";
import { ChatBubble, TypingIndicator } from "../components/chat/ChatBubble";
import PoweredBy from "../assets/powered.svg";

export default function Home() {
  const { messages, isTyping, sendMessage, clearChat, regenerateMessage } = useChatStore();
  const bottomRef = useRef(null);
  const menuButtonRef = useRef(null);
  const [isMenuOpen, setIsMenuOpen] = useState(false);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isTyping]);

  const hasMessages = messages.length > 1;

  const handleSendMessage = async (content) => {
    await sendMessage(content);
  };

  return (
    <div className="flex flex-col h-[calc(100vh-64px-80px)]">

      {/* Header */}
      <div className="w-full max-w-2xl mx-auto px-5 pt-4 flex-shrink-0">
        <div className="flex justify-end items-center gap-2">
          {hasMessages && (
            <button
              onClick={clearChat}
              className="w-9 h-9 rounded-full bg-white/6 flex items-center justify-center text-white/50 hover:bg-white/12 hover:text-white/80 transition-all"
              aria-label="Nova conversa"
            >
              <Plus size={18} />
            </button>
          )}
          <div className="relative">
            <button
              ref={menuButtonRef}
              onClick={() => setIsMenuOpen((prev) => !prev)}
              className="w-9 h-9 rounded-full bg-white/6 flex items-center justify-center text-white/50 hover:bg-white/12 hover:text-white/80 transition-all"
              aria-label="Mais opções"
            >
              <MoreVertical size={18} />
            </button>
            <ChatActionsMenu
              isOpen={isMenuOpen}
              onClose={() => setIsMenuOpen(false)}
              hasMessages={hasMessages}
              anchorRef={menuButtonRef}
            />
          </div>
        </div>
      </div>

      {/* Área de mensagens ou tela inicial */}
      <div className="flex-1 overflow-y-auto py-4">
        {!hasMessages ? (
          <div className="flex flex-col items-center justify-center h-full gap-6 px-5">
            <h1 className="text-white text-2xl font-bold text-center">
              Olá, como posso ajudá-lo?
            </h1>

            {/* Input centralizado */}
            <div className="w-full max-w-2xl">
              <ChatInput onSend={handleSendMessage} />
            </div>

            {/* Powered by */}
            <div className="flex flex-col items-center gap-2">
              <img
                src={PoweredBy}
                alt="Powered by ReFrame"
                className="h-12 object-contain select-none opacity-70"
                draggable={false}
              />
              <p className="text-white/15 text-[10px] text-center px-4">
                All rights reserved · Reframe Learning, LLC. &amp; TTL, LLC.
              </p>
            </div>
          </div>
        ) : (
          <div className="w-full max-w-2xl mx-auto px-5 flex flex-col gap-5 pb-2">
            {messages.map((msg, index) => {
              const isLastMessage = index === messages.length - 1;
              return (
                <ChatBubble
                  key={msg.id}
                  role={msg.role}
                  content={msg.content}
                  timestamp={msg.timestamp}
                  onRegenerate={isLastMessage && msg.role === "assistant" ? regenerateMessage : undefined}
                />
              );
            })}
            {isTyping && <TypingIndicator />}
            <div ref={bottomRef} />
          </div>
        )}
      </div>

      {/* Input fixo no bottom — só quando tem mensagens */}
      {hasMessages && (
        <div className="w-full max-w-2xl mx-auto px-5 pb-4 flex-shrink-0">
          <ChatInput onSend={handleSendMessage} />
        </div>
      )}
    </div>
  );
}