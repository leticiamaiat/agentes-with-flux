import { create } from "zustand";
import { persist } from "zustand/middleware";
import * as authService from "../services/authService";

export const useAuthStore = create(
  persist(
    (set) => ({
      user: null,
      isAuthenticated: false,
      isLoading: false,
      error: null,

      login: async (email, password) => {
        set({ isLoading: true, error: null });

        const result = await authService.login(email, password);

        if (result.success) {
          set({ user: result.user, isAuthenticated: true, isLoading: false });
          return { success: true };
        }

        set({
          error: result.error || "E-mail ou senha incorretos.",
          isLoading: false,
        });
        return { success: false };
      },

      register: async (name, email, password, extra = {}) => {
        set({ isLoading: true, error: null });

        const result = await authService.register(name, email, password, extra);

        if (!result.success) {
          set({
            error: result.error || "E-mail já cadastrado.",
            isLoading: false,
          });
          return { success: false };
        }

        set({ user: result.user, isAuthenticated: true, isLoading: false });
        return { success: true };
      },

      logout: () => {
        set({ user: null, isAuthenticated: false, error: null });
      },

      updateProfile: (updates) => {
        set((state) => ({ user: { ...state.user, ...updates } }));
      },

      resetPassword: async (token, password) => {
        set({ isLoading: true, error: null });
        const result = await authService.resetPassword(token, password);
        set({ isLoading: false });
        return result;
      },

      forgotPassword: async (email) => {
        set({ isLoading: true, error: null });
        const result = await authService.forgotPassword(email);
        set({ isLoading: false });
        return result;
      },

      clearError: () => set({ error: null }),
    }),
    {
      name: "ivibe-auth",
      partialize: (state) => ({
        user: state.user,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
);
