import { ToolCall } from '../../types';

interface ToolCallBlockProps {
  toolCalls: ToolCall[];
}

export function ToolCallBlock({ toolCalls }: ToolCallBlockProps) {
  if (!toolCalls || toolCalls.length === 0) return null;

  const getStatusIcon = (status: ToolCall['status']) => {
    switch (status) {
      case 'pending':
        return (
          <svg className="w-4 h-4 text-gray-400 animate-pulse" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <circle cx="12" cy="12" r="10" strokeWidth="2" />
          </svg>
        );
      case 'executing':
        return (
          <svg className="w-4 h-4 text-blue-500 animate-spin" fill="none" viewBox="0 0 24 24">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
          </svg>
        );
      case 'completed':
        return (
          <svg className="w-4 h-4 text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
          </svg>
        );
      case 'error':
        return (
          <svg className="w-4 h-4 text-red-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        );
    }
  };

  return (
    <div className="mt-3 space-y-2">
      {toolCalls.map((toolCall) => (
        <div key={toolCall.id} className="border border-gray-200 rounded-lg overflow-hidden">
          <div className="bg-gray-50 px-3 py-2 flex items-center gap-2">
            {getStatusIcon(toolCall.status)}
            <span className="font-mono text-sm font-semibold text-gray-700">
              {toolCall.tool}
            </span>
          </div>

          <div className="px-3 py-2 border-t border-gray-100">
            <p className="text-xs text-gray-500 mb-1">Input:</p>
            <pre className="font-mono text-xs bg-gray-50 p-2 rounded overflow-x-auto">
              {JSON.stringify(toolCall.input, null, 2)}
            </pre>
          </div>

          {toolCall.output !== undefined && (
            <div className="px-3 py-2 border-t border-gray-100 bg-gray-50">
              <p className="text-xs text-gray-500 mb-1">Output:</p>
              <pre className="font-mono text-xs bg-white p-2 rounded overflow-x-auto max-h-40">
                {toolCall.output || '(empty)'}
              </pre>
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
