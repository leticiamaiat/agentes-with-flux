import { useState } from "react";
import { Folder, Trash2, ChevronDown, ChevronRight } from "lucide-react";
import ChatItem from "./ChatItem";

export default function FolderGroup({ folder, chats, onDeleteChat, onDeleteFolder }) {
  const [isOpen, setIsOpen] = useState(true);

  const handleToggleFolder = () => setIsOpen((prev) => !prev);

  const handleDeleteFolder = (e) => {
    e.stopPropagation();
    onDeleteFolder(folder.id);
  };

  return (
    <div className="mt-2">
      <div 
        className="flex items-center justify-between py-3 cursor-pointer group px-4 -mx-4 hover:bg-white/[0.02] transition-colors"
        onClick={handleToggleFolder}
      >
        <div className="flex items-center gap-3">
          <Folder size={20} className="text-white/70" />
          <span className="text-white font-bold text-sm tracking-wide">
            {folder.name}
          </span>
        </div>

        <div className="flex items-center gap-4">
          <button 
            className="text-white/30 hover:text-[#FF5B00] transition-colors"
            onClick={handleDeleteFolder}
          >
            <Trash2 size={18} />
          </button>
          <button className="text-[#FF5B00] transition-transform duration-200">
            {isOpen ? <ChevronDown size={20} /> : <ChevronRight size={20} />}
          </button>
        </div>
      </div>

      {isOpen && (
        <div className="flex flex-col mt-1">
          {chats.length > 0 ? (
            chats.map((chat) => (
              <ChatItem 
                key={chat.id} 
                chat={chat} 
                onDeleteChat={onDeleteChat} 
              />
            ))
          ) : (
            <p className="text-white/30 text-xs py-3 px-2 italic">Pasta vazia</p>
          )}
        </div>
      )}
    </div>
  );
}