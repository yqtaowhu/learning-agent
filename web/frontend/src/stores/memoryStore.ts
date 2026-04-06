import { create } from 'zustand';
import { MemoryEntry } from '../types';

interface MemoryState {
  entries: MemoryEntry[];
  isLoading: boolean;
  searchQuery: string;
  filterType: string | null;

  fetchEntries: () => Promise<void>;
  searchEntries: (query: string) => Promise<void>;
  deleteEntry: (id: string) => Promise<void>;
  createEntry: (entry: Omit<MemoryEntry, 'id' | 'created_at' | 'accessed_at' | 'access_count'>) => Promise<void>;
  setFilterType: (type: string | null) => void;
}

export const useMemoryStore = create<MemoryState>((set, get) => ({
  entries: [],
  isLoading: false,
  searchQuery: '',
  filterType: null,

  fetchEntries: async () => {
    set({ isLoading: true });
    try {
      const res = await fetch('/api/memory');
      const data = await res.json();
      set({ entries: data, isLoading: false });
    } catch (e) {
      console.error('Failed to fetch memory:', e);
      set({ isLoading: false });
    }
  },

  searchEntries: async (query: string) => {
    set({ isLoading: true, searchQuery: query });
    try {
      const url = query
        ? `/api/memory/search?q=${encodeURIComponent(query)}`
        : '/api/memory';
      const res = await fetch(url);
      const data = await res.json();
      set({ entries: data, isLoading: false });
    } catch (e) {
      console.error('Failed to search memory:', e);
      set({ isLoading: false });
    }
  },

  deleteEntry: async (id: string) => {
    try {
      await fetch(`/api/memory/${id}`, { method: 'DELETE' });
      set({ entries: get().entries.filter((e) => e.id !== id) });
    } catch (e) {
      console.error('Failed to delete memory:', e);
    }
  },

  createEntry: async (entry) => {
    try {
      const res = await fetch('/api/memory', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          content: entry.content,
          type: entry.type,
          keywords: entry.keywords,
          importance: entry.importance,
        }),
      });
      await res.json();
      get().fetchEntries();
    } catch (e) {
      console.error('Failed to create memory:', e);
    }
  },

  setFilterType: (type) => {
    set({ filterType: type });
  },
}));
