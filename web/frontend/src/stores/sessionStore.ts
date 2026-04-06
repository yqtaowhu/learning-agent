import { create } from 'zustand';
import { Session } from '../types';

interface SessionState {
  sessions: Session[];
  isLoading: boolean;

  fetchSessions: () => Promise<void>;
  loadSession: (id: string) => Promise<{ id: string; messages: unknown[] } | null>;
  deleteSession: (id: string) => Promise<void>;
}

export const useSessionStore = create<SessionState>((set, get) => ({
  sessions: [],
  isLoading: false,

  fetchSessions: async () => {
    set({ isLoading: true });
    try {
      const res = await fetch('/api/sessions');
      const data = await res.json();
      set({ sessions: data, isLoading: false });
    } catch (e) {
      console.error('Failed to fetch sessions:', e);
      set({ isLoading: false });
    }
  },

  loadSession: async (id: string) => {
    try {
      const res = await fetch(`/api/sessions/${id}`);
      if (!res.ok) return null;
      return await res.json();
    } catch (e) {
      console.error('Failed to load session:', e);
      return null;
    }
  },

  deleteSession: async (id: string) => {
    try {
      await fetch(`/api/sessions/${id}`, { method: 'DELETE' });
      set({ sessions: get().sessions.filter((s) => s.id !== id) });
    } catch (e) {
      console.error('Failed to delete session:', e);
    }
  },
}));
