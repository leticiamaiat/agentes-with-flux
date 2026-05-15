import { create } from "zustand";
import { persist } from "zustand/middleware";

export const useFolderStore = create(
  persist(
    (set, get) => ({
      folders: [],

      createFolder: (name) => {
        const trimmed = name.trim();
        if (!trimmed) return { success: false, error: "Nome inválido." };

        const exists = get().folders.some(
          (f) => f.name.toLowerCase() === trimmed.toLowerCase()
        );
        if (exists) return { success: false, error: "Já existe uma pasta com esse nome." };

        const folder = {
          id: String(Date.now()),
          name: trimmed,
          conversations: [],
          createdAt: new Date().toISOString(),
        };

        set((state) => ({ folders: [...state.folders, folder] }));
        return { success: true, folder };
      },

      deleteFolder: (id) => {
        set((state) => ({
          folders: state.folders.filter((f) => f.id !== id),
        }));
      },

      renameFolder: (id, name) => {
        set((state) => ({
          folders: state.folders.map((f) =>
            f.id === id ? { ...f, name: name.trim() } : f
          ),
        }));
      },

      addConversationToFolder: (folderId, conversation) => {
        set((state) => ({
          folders: state.folders.map((f) =>
            f.id === folderId
              ? { ...f, conversations: [...f.conversations, conversation] }
              : f
          ),
        }));
      },
    }),
    { name: "ivibe-folders" }
  )
);