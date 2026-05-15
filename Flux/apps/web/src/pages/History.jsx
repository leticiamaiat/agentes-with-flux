import { useEffect, useState, useRef, useMemo, useCallback } from "react";
import { MoreVertical } from "lucide-react";
import { getHistory } from "../services/historyService";
import HistoryActionsMenu from "../components/modals/HistoryActionsMenu"; 
import FolderGroup from "../components/history/FolderGroup";
import ChatItem from "../components/history/ChatItem";

export default function History() {
  const [historyData, setHistoryData] = useState([]);
  const [foldersData, setFoldersData] = useState([]);
  const [isPageMenuOpen, setIsPageMenuOpen] = useState(false);
  
  const pageMenuAnchorRef = useRef(null);

  useEffect(() => {
    let isMounted = true;

    getHistory().then((data) => {
      if (isMounted) {
        setHistoryData(data.history || []);
        setFoldersData(data.folders || []);
      }
    });

    return () => {
      isMounted = false;
    };
  }, []);

  const handleDeleteChat = useCallback((idToRemove) => {
    setHistoryData((prev) => prev.filter((chat) => chat.id !== idToRemove));
  }, []);

  const handleDeleteFolder = useCallback((folderIdToRemove) => {
    setFoldersData((prev) => prev.filter((folder) => folder.id !== folderIdToRemove));
    setHistoryData((prev) => prev.filter((chat) => chat.folderId !== folderIdToRemove));
  }, []);

  const handleTogglePageMenu = () => setIsPageMenuOpen((prev) => !prev);
  const handleClosePageMenu = () => setIsPageMenuOpen(false);

  const unassignedChats = useMemo(() => {
    return historyData.filter((chat) => chat.folderId === null);
  }, [historyData]);

  const foldersWithChats = useMemo(() => {
    return foldersData.map((folder) => ({
      ...folder,
      chats: historyData.filter((chat) => chat.folderId === folder.id),
    }));
  }, [foldersData, historyData]);

  return (
    <div className="min-h-screen bg-[#0D0D0F] text-white pt-6 pb-24 px-6 overflow-y-auto">
      <div className="max-w-3xl mx-auto">
        
        <div className="flex items-center justify-between mb-6 relative">
          <h2 className="text-[rgba(255,255,255,0.5)] text-xs font-bold uppercase tracking-widest">
            Conversas Recentes:
          </h2>
          
          <button 
            ref={pageMenuAnchorRef}
            onClick={handleTogglePageMenu}
            className="w-8 h-8 rounded-full flex items-center justify-center transition-colors hover:bg-white/10 bg-white/5"
          >
            <MoreVertical size={16} className="text-[#FF5B00]" />
          </button>

          <HistoryActionsMenu 
            isOpen={isPageMenuOpen} 
            onClose={handleClosePageMenu} 
            anchorRef={pageMenuAnchorRef} 
          />
        </div>

        <div className="flex flex-col mb-6">
          {unassignedChats.map((chat) => (
            <ChatItem 
              key={chat.id} 
              chat={chat} 
              onDeleteChat={handleDeleteChat} 
            />
          ))}
        </div>

        <div className="flex flex-col gap-2">
          {foldersWithChats.map((folderData) => (
            <FolderGroup 
              key={folderData.id} 
              folder={folderData} 
              chats={folderData.chats} 
              onDeleteChat={handleDeleteChat} 
              onDeleteFolder={handleDeleteFolder}
            />
          ))}
        </div>

      </div>
    </div>
  );
}
