import { create } from "zustand";
import {
  getInitialNotifications,
  getNotifications,
} from "../services/notificationsService";

export const useNotificationStore = create((set, get) => ({
  notifications: getInitialNotifications(),

  loadNotifications: async () => {
    const notifications = await getNotifications();
    set({ notifications });
  },

  get unreadCount() {
    return get().notifications.filter((n) => !n.read).length;
  },

  markAsRead: (id) => {
    set((state) => ({
      notifications: state.notifications.map((n) =>
        n.id === id ? { ...n, read: true } : n
      ),
    }));
  },

  markAllAsRead: () => {
    set((state) => ({
      notifications: state.notifications.map((n) => ({ ...n, read: true })),
    }));
  },

  removeNotification: (id) => {
    set((state) => ({
      notifications: state.notifications.filter((n) => n.id !== id),
    }));
  },
}));
