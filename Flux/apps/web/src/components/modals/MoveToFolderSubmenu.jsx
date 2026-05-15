import { X, FolderPlus, Folder, FolderDown } from "lucide-react";
import { useChatStore } from "../../store/useChatStore";

export default function MoveToFolderSubmenu({ 
  isOpen, 
  onClose, 
  onOpenNewFolder,
  yOffset = 0 // Recebe a altura exata do botão clicado para ficar alinhado
}) {
  // Puxa as pastas reais do usuário (pode apagar o mock!)
  const folders = useChatStore((state) => state.folders) || [];

  if (!isOpen) return null;

  const handleMove = () => {
    // TODO: Lógica para mover a conversa
    onClose();
  };

  const handleNewFolderClick = () => {
    onClose(); // Fecha o submenu de mover
    onOpenNewFolder(); // Abre o modal de criar nova pasta
  };

  return (
    // Removemos o "fixed inset-0 bg-black/50" e colocamos "absolute right-0"
    <div 
      className="absolute right-0 z-[60] flex flex-col rounded-2xl overflow-hidden min-w-[240px] py-2 shadow-2xl"
      style={{
        background: "#161619", // Cor baseada na sua imagem
        border: "1px solid rgba(255,255,255,0.08)",
        top: `${yOffset}px`, // Alinha com o botão "Mover para"
      }}
      onClick={(e) => e.stopPropagation()} // Evita que o clique feche os menus por acidente
    >
      {/* Cabeçalho */}
      <div className="flex items-center justify-between px-4 py-2 mb-1">
        <div className="flex items-center gap-3">
          {/* Troquei FolderInput pelo FolderDown igual ao da imagem */}
          <FolderDown size={18} style={{ color: "#FF5B00" }} />
          <span className="text-[rgba(255,255,255,0.85)] font-medium text-sm">
            Mover para a pasta
          </span>
        </div>
        <button 
          onClick={onClose}
          className="transition-opacity hover:opacity-80 active:opacity-60 p-1 -mr-1"
        >
          <X size={18} style={{ color: "#FF5B00" }} />
        </button>
      </div>

      <div className="h-px w-full my-1" style={{ background: "rgba(255,255,255,0.06)" }} />

      {/* Opção: Nova Pasta */}
      <button 
        onClick={handleNewFolderClick}
        className="flex items-center gap-3 w-full px-4 py-2.5 text-sm font-medium transition-colors hover:bg-white/5 active:bg-white/8 text-[rgba(255,255,255,0.85)]"
      >
        <FolderPlus size={18} style={{ color: "#FF5B00", flexShrink: 0 }} />
        <span className="flex-1 text-left">Nova Pasta</span>
      </button>

      {/* Lista de Pastas do Usuário */}
      <div className="max-h-48 overflow-y-auto custom-scrollbar flex flex-col">
        {folders.map((folder) => (
          <button 
            key={folder.id}
            onClick={() => handleMove(folder.id)}
            className="flex items-center gap-3 w-full px-4 py-2.5 text-sm font-medium transition-colors hover:bg-white/5 active:bg-white/8 text-[rgba(255,255,255,0.85)]"
          >
            <Folder size={18} style={{ color: "#FF5B00", flexShrink: 0 }} />
            <span className="flex-1 text-left truncate">{folder.name}</span>
          </button>
        ))}
      </div>
    </div>
  );
}
