import { MemoryEntry as MemoryEntryType } from '../../types';

interface MemoryEntryProps {
  entry: MemoryEntryType;
  onDelete: (id: string) => void;
}

export function MemoryEntry({ entry, onDelete }: MemoryEntryProps) {
  const formatDate = (timestamp: number) => {
    return new Date(timestamp * 1000).toLocaleDateString();
  };

  const getTypeColor = (type: string) => {
    switch (type) {
      case 'user':
        return 'bg-blue-100 text-blue-700';
      case 'feedback':
        return 'bg-red-100 text-red-700';
      case 'project':
        return 'bg-green-100 text-green-700';
      case 'reference':
        return 'bg-purple-100 text-purple-700';
      case 'system':
        return 'bg-gray-100 text-gray-700';
      default:
        return 'bg-gray-100 text-gray-700';
    }
  };

  return (
    <div className="bg-white border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-2">
            <span className={`px-2 py-0.5 text-xs font-medium rounded ${getTypeColor(entry.type)}`}>
              {entry.type}
            </span>
            <span className="text-xs text-gray-400">
              {formatDate(entry.created_at)}
            </span>
            <span className="text-xs text-gray-400">
              Importance: {entry.importance}
            </span>
          </div>

          <p className="text-sm text-gray-800 mb-2 whitespace-pre-wrap">{entry.content}</p>

          {entry.keywords.length > 0 && (
            <div className="flex flex-wrap gap-1">
              {entry.keywords.map((keyword, i) => (
                <span key={i} className="px-2 py-0.5 text-xs bg-gray-100 text-gray-600 rounded">
                  {keyword}
                </span>
              ))}
            </div>
          )}
        </div>

        <button
          onClick={() => onDelete(entry.id)}
          className="p-1 text-gray-400 hover:text-red-500 hover:bg-red-50 rounded transition-colors"
          title="Delete"
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
          </svg>
        </button>
      </div>
    </div>
  );
}
