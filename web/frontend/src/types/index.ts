export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  thinking?: string;
  toolCalls?: ToolCall[];
  timestamp: number;
}

export interface ToolCall {
  id: string;
  tool: string;
  input: Record<string, unknown>;
  output?: string;
  status: 'pending' | 'executing' | 'completed' | 'error';
}

export interface MemoryEntry {
  id: string;
  type: 'user' | 'feedback' | 'project' | 'reference' | 'system';
  content: string;
  keywords: string[];
  created_at: number;
  accessed_at: number;
  access_count: number;
  ttl: number | null;
  importance: number;
  metadata: Record<string, unknown>;
}

export interface Session {
  id: string;
  created_at: number;
  updated_at: number;
}

export type WSStatus = 'idle' | 'connecting' | 'connected' | 'error';

export interface ServerEvent {
  type: string;
  content?: string;
  tool?: string;
  input?: Record<string, unknown>;
  output?: string;
  id?: string;
  message?: string;
}
