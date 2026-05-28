import { create } from 'zustand';

export interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  status?: string;
  result?: any;
}

export interface SystemStats {
  cpu: number;
  memory: number;
  disk: number;
}

export interface ConfirmationRequest {
  id: string;
  action: string;
  details: string;
}

interface AppState {
  isConnected: boolean;
  isVoiceActive: boolean;
  systemStats: SystemStats;
  messages: Message[];
  logs: string[];
  pendingConfirmation: ConfirmationRequest | null;
  activeScreen: string; // 'dashboard' | 'voice' | 'tools' | 'system' | 'memory' | 'logs' | 'projects' | 'ai'

  setIsConnected: (connected: boolean) => void;
  setIsVoiceActive: (active: boolean) => void;
  setSystemStats: (stats: SystemStats) => void;
  addMessage: (msg: Message) => void;
  addLog: (log: string) => void;
  clearLogs: () => void;
  setPendingConfirmation: (req: ConfirmationRequest | null) => void;
  setActiveScreen: (screen: string) => void;
}

export const useStore = create<AppState>((set) => ({
  isConnected: false,
  isVoiceActive: false,
  systemStats: { cpu: 0, memory: 0, disk: 0 },
  messages: [
    {
      role: 'assistant',
      content: 'Merhaba! Ben FRIDAY. Bilgisayarınızı sesli veya yazılı olarak kontrol etmenize yardımcı olmaya hazırım.',
      timestamp: new Date().toLocaleTimeString()
    }
  ],
  logs: [],
  pendingConfirmation: null,
  activeScreen: 'dashboard',

  setIsConnected: (connected) => set({ isConnected: connected }),
  setIsVoiceActive: (active) => set({ isVoiceActive: active }),
  setSystemStats: (stats) => set({ systemStats: stats }),
  addMessage: (msg) => set((state) => ({ messages: [...state.messages, msg] })),
  addLog: (log) => set((state) => ({ logs: [...state.logs.slice(-299), log] })), // Cap at 300 logs
  clearLogs: () => set({ logs: [] }),
  setPendingConfirmation: (req) => set({ pendingConfirmation: req }),
  setActiveScreen: (screen) => set({ activeScreen: screen })
}));
