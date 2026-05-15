import { create } from "zustand";

export const useAgentStore = create((set, get) => ({
  sessions: [],
  currentSession: null,
  selectedChannel: null,
  loading: false,
  error: null,

  setSelectedChannel: (channel) => {
    set({ selectedChannel: channel, currentSession: null, sessions: [] });
  },

  setSessions: (sessions) => set({ sessions }),

  addSession: (session) => {
    const current = get().sessions;
    set({ sessions: [session, ...current] });
  },

  setCurrentSession: (session) => set({ currentSession: session }),

  setLoading: (loading) => set({ loading }),

  setError: (error) => set({ error }),

  clearError: () => set({ error: null }),

  addMessageToSession: (sessionId, message) => {
    const { currentSession } = get();
    if (currentSession?.id === sessionId) {
      set({
        currentSession: {
          ...currentSession,
          messages: [...(currentSession.messages || []), message],
          lastMessageAt: message.createdAt,
        },
      });
    }
  },

  addFeedbackToSession: (sessionId, feedback) => {
    const { currentSession } = get();
    if (currentSession?.id === sessionId) {
      set({
        currentSession: {
          ...currentSession,
          feedback: [...(currentSession.feedback || []), feedback],
        },
      });
    }
  },

  closeSession: (sessionId) => {
    const { sessions, currentSession } = get();
    const updated = sessions.map((s) =>
      s.id === sessionId ? { ...s, status: "CLOSED", endedAt: new Date() } : s
    );
    set({ sessions: updated });
    if (currentSession?.id === sessionId) {
      set({ currentSession: { ...currentSession, status: "CLOSED" } });
    }
  },
}));
