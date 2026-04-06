import { useState } from 'react';
import { Header } from './components/Layout/Header';
import { Sidebar } from './components/Layout/Sidebar';
import { ChatContainer } from './components/Chat/ChatContainer';
import { MemoryPanel } from './components/Memory/MemoryPanel';

export default function App() {
  const [showMemory, setShowMemory] = useState(false);

  return (
    <div className="h-screen flex">
      <Sidebar onShowMemory={() => setShowMemory(true)} />

      <div className="flex-1 flex flex-col">
        <Header />
        <ChatContainer />
      </div>

      <MemoryPanel isOpen={showMemory} onClose={() => setShowMemory(false)} />
    </div>
  );
}
