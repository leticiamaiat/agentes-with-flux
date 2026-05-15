import React from "react";
import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom"; // <-- IMPORTAÇÃO DO ROUTER
import {
  MessageSquare,
  FolderInput,
  Share2,
  Trash2,
  FolderPlus,
  ChevronRight,
  X,
  Folder,
} from "lucide-react";
import NewFolderModal from "./NewFolderModal.jsx";
import { useChatStore } from "../../store/useChatStore";

// ── Item base ──────────────────────────────────────────────────
const MenuItem = React.forwardRef(({ icon: Icon, label, onClick, showArrow = false, danger = false, className = "" }, ref) => {
  return (
    <button
      ref={ref}
      onClick={onClick}
      className={`flex items-center gap-3 w-full px-4 py-3 text-sm font-medium transition-colors hover:bg-white/5 active:bg-white/8 ${className}`}
      style={{ color: danger ? "#FF5B00" : "rgba(255,255,255,0.85)" }}
    >
      <Icon size={18} style={{ color: "#FF5B00", flexShrink: 0 }} />
      <span className="flex-1 text-left">{label}</span>
      {showArrow && (
        <ChevronRight size={14} className="text-white/30 flex-shrink-0" />
      )}
    </button>
  );
});

function Divider() {
  return <div className="h-px mx-4" style={{ background: "rgba(255,255,255,0.06)" }} />;
}

// ── Submenu de Mover Para ──────────────────────────────────────
function MoveToFolderSubmenu({ onClose, onOpenNewFolder, yOffset }) {
  const folders = useChatStore((state) => state.folders);

  const handleMove = () => {
    onClose();
  };

  const handleNewFolderClick = () => {
    onClose();
    onOpenNewFolder();
  };

  return (
    <div
      className="absolute top-0 right-0 z-[51] rounded-2xl overflow-hidden min-w-[220px] py-1 custom-scrollbar"
      style={{
        background: "#1a1a20",
        border: "1px solid rgba(255,255,255,0.08)",
        boxShadow: "0 8px 32px rgba(0,0,0,0.5)",
        transform: `translateY(${yOffset}px)`,
      }}
    >
      <div className="flex items-center justify-between px-4 py-2 mb-1">
        <div className="flex items-center gap-2.5">
          <FolderInput size={18} style={{ color: "#FF5B00" }} />
          <span className="text-[rgba(255,255,255,0.85)] font-medium text-sm">
            Mover para
          </span>
        </div>
        <button onClick={onClose} className="transition-opacity hover:opacity-80 active:opacity-60">
          <X size={18} style={{ color: "#FF5B00" }} />
        </button>
      </div>
      <Divider />
      <MenuItem icon={FolderPlus} label="Nova Pasta" onClick={handleNewFolderClick} />
      <div className="max-h-52 overflow-y-auto custom-scrollbar">
        {folders.map((folder) => (
          <MenuItem key={folder.id} icon={Folder} label={folder.name} onClick={() => handleMove(folder.id)} />
        ))}
      </div>
    </div>
  );
}

// ── Menu sem mensagens ─────────────────────────────────────────
function EmptyChatMenu({ onClose, onNewFolder }) {
  return (
    <>
      <MenuItem icon={FolderPlus} label="Nova pasta" onClick={() => { onClose(); onNewFolder(); }} showArrow />
      <Divider />
      <MenuItem icon={Share2} label="Compartilhar" onClick={() => { onClose(); }} />
    </>
  );
}

// ── Menu com mensagens ─────────────────────────────────────────
function ActiveChatMenu({ onClose, onOpenMoveSubmenu, moveOptionRef }) {
  const navigate = useNavigate(); // <-- HOOK DE NAVEGAÇÃO

  return (
    <>
      <MenuItem
        icon={MessageSquare}
        label="Conversas"
        onClick={() => { 
          onClose(); 
          navigate("/history"); // <-- NAVEGA PARA A PÁGINA HISTORY
        }}
      />
      <Divider />
      <MenuItem
        ref={moveOptionRef}
        icon={FolderInput}
        label="Mover para"
        onClick={onOpenMoveSubmenu}
        showArrow
        className="relative"
      />
      <Divider />
      <MenuItem icon={Share2} label="Compartilhar" onClick={() => { onClose(); }} />
      <Divider />
      <MenuItem icon={Trash2} label="Excluir" danger onClick={() => { onClose(); }} />
    </>
  );
}

// ── Menu principal ─────────────────────────────────────────────
export default function ChatActionsMenu({ isOpen, onClose, hasMessages, anchorRef }) {
  const menuRef = useRef(null);
  const moveOptionRef = useRef(null);
  const [isFolderModalOpen, setIsFolderModalOpen] = useState(false);
  const [isMoveSubmenuOpen, setIsMoveSubmenuOpen] = useState(false);
  const [submenuYOffset, setSubmenuYOffset] = useState(0);

  // Fecha ao clicar fora
  useEffect(() => {
    if (!isOpen) return;
    const handleClickOutside = (e) => {
      if (
        menuRef.current && !menuRef.current.contains(e.target) &&
        anchorRef?.current && !anchorRef.current.contains(e.target)
      ) {
        setIsMoveSubmenuOpen(false);
        onClose();
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, [isOpen, onClose, anchorRef]);

  // Fecha no Escape
  useEffect(() => {
    if (!isOpen) return;
    const handleKey = (e) => {
      if (e.key === "Escape") {
        if (isMoveSubmenuOpen) setIsMoveSubmenuOpen(false);
        else onClose();
      }
    };
    document.addEventListener("keydown", handleKey);
    return () => document.removeEventListener("keydown", handleKey);
  }, [isOpen, onClose, isMoveSubmenuOpen]);

  const handleOpenMoveSubmenu = () => {
    if (moveOptionRef.current) {
      setSubmenuYOffset(moveOptionRef.current.offsetTop);
      setIsMoveSubmenuOpen(true);
    }
  };

  if (!isOpen && !isFolderModalOpen) return null;

  return (
    <>
      {isOpen && (
        <div
          ref={menuRef}
          className="absolute right-0 top-full mt-2 z-50 rounded-2xl min-w-[200px] py-1 relative"
          style={{
            background: "#1a1a20",
            border: "1px solid rgba(255,255,255,0.08)",
            boxShadow: "0 8px 32px rgba(0,0,0,0.5)",
          }}
        >
          {hasMessages ? (
            <ActiveChatMenu 
              onClose={onClose} 
              onOpenMoveSubmenu={handleOpenMoveSubmenu}
              moveOptionRef={moveOptionRef}
            />
          ) : (
            <EmptyChatMenu onClose={onClose} onNewFolder={() => setIsFolderModalOpen(true)} />
          )}

          {isMoveSubmenuOpen && (
            <MoveToFolderSubmenu
              yOffset={submenuYOffset}
              onClose={() => setIsMoveSubmenuOpen(false)}
              onOpenNewFolder={() => setIsFolderModalOpen(true)}
            />
          )}
        </div>
      )}

      <NewFolderModal
        isOpen={isFolderModalOpen}
        onClose={() => setIsFolderModalOpen(false)}
      />
    </>
  );
}
