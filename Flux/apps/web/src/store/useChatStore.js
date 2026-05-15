import { create } from 'zustand';
import { mockMessages } from '../mock/messages';
import { sendChatMessage } from '../services/chatService';

export const useChatStore = create((set, get) => ({
  // ── ESTADO DAS PASTAS ──
  folders: [
    { id: 1, name: "Vendas São Paulo" },
    { id: 2, name: "Vendas RJ" },
  ],

  // ── AÇÃO PARA CRIAR NOVA PASTA ──
  addFolder: (folderName) => {
    set((state) => ({
      folders: [
        ...state.folders,
        { id: Date.now(), name: folderName }
      ]
    }));
  },

  // ── SEUS ESTADOS ORIGINAIS DE CHAT ──
  messages: mockMessages,
  isTyping: false,

  sendMessage: async (content) => {
    // 1. Adiciona a mensagem do usuário
    const userMessage = {
      id: Date.now().toString(),
      role: "user",
      content,
      timestamp: new Date().toISOString(),
    };

    set((state) => ({
      messages: [...state.messages, userMessage],
      isTyping: true
    }));

    // 2. Chama a API real do chatbot
    try {
      const response = await sendChatMessage(content, 'FLUX');

      if (response.success) {
        const aiMessage = {
          id: (Date.now() + 1).toString(),
          role: "assistant",
          content: response.reply,
          timestamp: new Date().toISOString(),
        };
        set((state) => ({
          messages: [...state.messages, aiMessage],
          isTyping: false
        }));
      } else {
        throw new Error(response.error);
      }
    } catch (error) {
      console.error('Chat error:', error);
      const errorMessage = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: "Desculpe, ocorreu um erro ao processar sua mensagem. Verifique se a API está conectada.",
        timestamp: new Date().toISOString(),
      };
      set((state) => ({
        messages: [...state.messages, errorMessage],
        isTyping: false
      }));
    }
  },

  regenerateMessage: async () => {
    const { messages } = get();
    const lastUserMessage = [...messages].reverse().find(m => m.role === "user");

    if (!lastUserMessage) return;

    // Remove a última resposta da IA e ativa o isTyping
    set((state) => ({
      messages: state.messages.slice(0, -1),
      isTyping: true,
    }));

    // Chama a API para gerar uma nova resposta
    try {
      const response = await sendChatMessage(lastUserMessage.content, 'tulio');

      if (response.success) {
        const newAiMessage = {
          id: Date.now().toString(),
          role: "assistant",
          content: response.reply,
          timestamp: new Date().toISOString(),
        };
        set((state) => ({
          messages: [...state.messages, newAiMessage],
          isTyping: false,
        }));
      } else {
        throw new Error(response.error);
      }
    } catch (error) {
      console.error('Regenerate error:', error);
      const errorMessage = {
        id: Date.now().toString(),
        role: "assistant",
        content: "Erro ao regenerar resposta. Tente novamente.",
        timestamp: new Date().toISOString(),
      };
      set((state) => ({
        messages: [...state.messages, errorMessage],
        isTyping: false,
      }));
    }
  },

  clearChat: () => {
    set({ messages: [mockMessages[0]] });
  },
}));