import { useChatStore } from '../../stores/chatStore';

export function Header() {
  const { wsStatus, connect, disconnect, saveSession } = useChatStore();

  const getStatusColor = () => {
    switch (wsStatus) {
      case 'connected':
        return 'bg-green-500';
      case 'connecting':
        return 'bg-yellow-500';
      case 'error':
        return 'bg-red-500';
      default:
        return 'bg-gray-500';
    }
  };

  const getStatusText = () => {
    switch (wsStatus) {
      case 'connected':
        return 'Connected';
      case 'connecting':
        return 'Connecting...';
      case 'error':
        return 'Error';
      default:
        return 'Disconnected';
    }
  };

  return (
    <header className="h-14 bg-gray-800 text-white flex items-center justify-between px-4 border-b border-gray-700">
      <div className="flex items-center gap-3">
        <h1 className="text-lg font-semibold">Learning Agent</h1>
        <div className="flex items-center gap-2">
          <div className={`w-2 h-2 rounded-full ${getStatusColor()}`} />
          <span className="text-sm text-gray-400">{getStatusText()}</span>
        </div>
      </div>

      <div className="flex items-center gap-2">
        {wsStatus === 'connected' ? (
          <>
            <button
              onClick={saveSession}
              className="px-3 py-1.5 text-sm bg-gray-700 hover:bg-gray-600 rounded-lg transition-colors"
            >
              Save Session
            </button>
            <button
              onClick={disconnect}
              className="px-3 py-1.5 text-sm bg-red-600 hover:bg-red-700 rounded-lg transition-colors"
            >
              Disconnect
            </button>
          </>
        ) : (
          <button
            onClick={connect}
            disabled={wsStatus === 'connecting'}
            className="px-3 py-1.5 text-sm bg-blue-600 hover:bg-blue-700 rounded-lg transition-colors disabled:opacity-50"
          >
            Connect
          </button>
        )}
      </div>
    </header>
  );
}
