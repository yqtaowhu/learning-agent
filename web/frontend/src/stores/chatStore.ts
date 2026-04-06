import { create } from 'zustand';
import { Message, ToolCall, WSStatus } from '../types';

interface ChatState {
  messages: Message[];
  isStreaming: boolean;
  currentSessionId: string | null;
  wsStatus: WSStatus;
  ws: WebSocket | null;

  connect: () => void;
  disconnect: () => void;
  sendMessage: (content: string) => void;
  clearMessages: () => void;
  clearConversation: () => void;
  saveSession: () => void;
}

let messageCounter = 0;
let toolCallCounter = 0;

const generateId = () => `msg_${++messageCounter}`;
const generateToolId = () => `tool_${++toolCallCounter}`;

export const useChatStore = create<ChatState>((set, get) => ({
  messages: [],
  isStreaming: false,
  currentSessionId: null,
  wsStatus: 'idle',
  ws: null,

  connect: () => {
    const { wsStatus, ws } = get();
    if (wsStatus === 'connected' || wsStatus === 'connecting') return;
    if (ws) ws.close();

    set({ wsStatus: 'connecting' });

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws/chat`;

    const socket = new WebSocket(wsUrl);

    socket.onopen = () => {
      set({ wsStatus: 'connected', ws: socket });
    };

    socket.onclose = () => {
      set({ wsStatus: 'idle', ws: null });
    };

    socket.onerror = () => {
      set({ wsStatus: 'error', ws: null });
    };

    socket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      const { messages } = get();

      switch (data.type) {
        case 'thinking': {
          const lastMsg = messages[messages.length - 1];
          if (lastMsg && lastMsg.role === 'assistant' && lastMsg.id.startsWith('msg_')) {
            set({
              messages: messages.map((m, i) =>
                i === messages.length - 1
                  ? { ...m, thinking: (m.thinking || '') + data.content }
                  : m
              ),
            });
          }
          break;
        }

        case 'tool_call': {
          const lastMsg = messages[messages.length - 1];
          const toolCall: ToolCall = {
            id: data.id || generateToolId(),
            tool: data.tool,
            input: data.input || {},
            status: 'executing',
          };

          if (lastMsg && lastMsg.role === 'assistant' && lastMsg.id.startsWith('msg_')) {
            set({
              messages: messages.map((m, i) =>
                i === messages.length - 1
                  ? { ...m, toolCalls: [...(m.toolCalls || []), toolCall] }
                  : m
              ),
            });
          }
          break;
        }

        case 'tool_result': {
          set({
            messages: messages.map((m) =>
              m.role === 'assistant' && m.toolCalls
                ? {
                    ...m,
                    toolCalls: m.toolCalls.map((tc) =>
                      tc.id === data.id
                        ? { ...tc, output: data.output, status: 'completed' as const }
                        : tc
                    ),
                  }
                : m
            ),
          });
          break;
        }

        case 'assistant': {
          const lastMsg = messages[messages.length - 1];
          if (lastMsg && lastMsg.role === 'assistant' && !lastMsg.content && !lastMsg.toolCalls?.length) {
            set({
              messages: messages.map((m, i) =>
                i === messages.length - 1 ? { ...m, content: data.content } : m
              ),
            });
          } else {
            set({
              messages: [
                ...messages,
                {
                  id: generateId(),
                  role: 'assistant' as const,
                  content: data.content,
                  timestamp: Date.now(),
                },
              ],
            });
          }
          set({ isStreaming: false });
          break;
        }

        case 'done': {
          // Clear thinking state from the last assistant message
          set((state) => ({
            isStreaming: false,
            messages: state.messages.map((m, i) =>
              i === state.messages.length - 1 && m.role === 'assistant'
                ? { ...m, thinking: undefined }
                : m
            ),
          }));
          break;
        }

        case 'error': {
          console.error('Server error:', data.message);
          set({ isStreaming: false });
          break;
        }

        case 'session_saved': {
          set({ currentSessionId: data.id });
          break;
        }
      }
    };
  },

  disconnect: () => {
    const { ws } = get();
    if (ws) {
      ws.close();
      set({ ws: null, wsStatus: 'idle' });
    }
  },

  sendMessage: (content: string) => {
    const { ws, wsStatus, messages } = get();

    if (wsStatus !== 'connected') return;

    const userMessage: Message = {
      id: generateId(),
      role: 'user',
      content,
      timestamp: Date.now(),
    };

    const assistantPlaceholder: Message = {
      id: generateId(),
      role: 'assistant',
      content: '',
      timestamp: Date.now(),
    };

    set({
      messages: [...messages, userMessage, assistantPlaceholder],
      isStreaming: true,
    });

    ws?.send(JSON.stringify({ type: 'user_message', content }));
  },

  clearMessages: () => {
    set({ messages: [], currentSessionId: null });
  },

  clearConversation: () => {
    const { ws, wsStatus } = get();
    if (wsStatus === 'connected' && ws) {
      ws.send(JSON.stringify({ type: 'clear' }));
    }
    set({ messages: [], currentSessionId: null });
  },

  saveSession: () => {
    const { ws, wsStatus } = get();
    if (wsStatus === 'connected' && ws) {
      ws.send(JSON.stringify({ type: 'save_session' }));
    }
  },
}));
