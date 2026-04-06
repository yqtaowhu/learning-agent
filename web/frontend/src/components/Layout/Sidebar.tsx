import { useEffect } from 'react';
import { useSessionStore } from '../../stores/sessionStore';
import { useChatStore } from '../../stores/chatStore';

interface SidebarProps {
  onShowMemory: () => void;
}

export function Sidebar({ onShowMemory }: SidebarProps) {
  const { sessions, fetchSessions, loadSession, deleteSession } = useSessionStore();
  const { clearMessages } = useChatStore();

  useEffect(() => {
    fetchSessions();
  }, [fetchSessions]);

  const handleNewChat = () => {
    clearMessages();
  };

  const handleLoadSession = async (id: string) => {
    const session = await loadSession(id);
    if (session) {
      clearMessages();
    }
  };

  const formatTime = (timestamp: number) => {
    const date = new Date(timestamp * 1000);
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className="w-64 bg-gray-900 text-white flex flex-col h-full">
      <div className="p-4 border-b border-gray-700">
        <button
          onClick={handleNewChat}
          className="w-full py-2 px-4 bg-blue-600 hover:bg-blue-700 rounded-lg font-medium transition-colors"
        >
          + New Chat
        </button>
      </div>

      <div className="flex-1 overflow-y-auto">
        <div className="p-2">
          <h3 className="px-2 py-1 text-xs font-semibold text-gray-400 uppercase">Sessions</h3>
          {sessions.map((session) => (
            <div
              key={session.id}
              className="group flex items-center justify-between px-2 py-2 hover:bg-gray-800 rounded-lg cursor-pointer"
              onClick={() => handleLoadSession(session.id)}
            >
              <div className="flex-1 min-w-0">
                <p className="text-sm truncate">{formatTime(session.updated_at)}</p>
              </div>
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  deleteSession(session.id);
                }}
                className="opacity-0 group-hover:opacity-100 p-1 hover:bg-gray-700 rounded transition-opacity"
              >
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          ))}
        </div>
      </div>

      <div className="p-4 border-t border-gray-700">
        <button
          onClick={onShowMemory}
          className="w-full py-2 px-4 bg-gray-800 hover:bg-gray-700 rounded-lg font-medium transition-colors text-sm"
        >
          Memory Panel
        </button>
      </div>
    </div>
  );
}
