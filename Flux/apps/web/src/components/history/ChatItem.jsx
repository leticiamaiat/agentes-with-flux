import { useState, useRef } from "react";
import { MoreHorizontal } from "lucide-react";
import ChatItemActionsMenu from "../modals/ChatItemActionsMenu";

export default function ChatItem({ chat, onDeleteChat }) {
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const buttonRef = useRef(null);

  const handleToggleMenu = (e) => {
    e.stopPropagation();
    setIsMenuOpen((prev) => !prev);
  };

  const handleCloseMenu = () => setIsMenuOpen(false);

  return (
    <div className="flex items-center justify-between py-4 group cursor-pointer hover:bg-white/[0.02] px-4 -mx-4 transition-colors relative">
      <p className="text-[rgba(255,255,255,0.7)] text-sm pr-4 line-clamp-2">
        {chat.title}
      </p>
      
      <button 
        ref={buttonRef}
        onClick={handleToggleMenu}
        className="text-[#FF5B00] opacity-80 hover:opacity-100 p-1 flex-shrink-0 transition-opacity"
      >
        <MoreHorizontal size={20} />
      </button>

      <div className="absolute right-6 top-10 z-50">
        <ChatItemActionsMenu 
          isOpen={isMenuOpen} 
          onClose={handleCloseMenu} 
          anchorRef={buttonRef} 
          onDelete={() => onDeleteChat(chat.id)} 
        />
      </div>
    </div>
  );
}