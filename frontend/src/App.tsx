import { useState } from 'react';
import './App.css';
import { GameSetup } from './components/GameSetup';
import { ChatInterface } from './components/ChatInterface';
import { startNewSession } from './api';

function App() {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [inGame, setInGame] = useState(false);

  const handleStartGame = async (_hasCharacter: boolean, _hasAdventure: boolean) => {
    // In strict mode we might ask backend first, but here we just start a session
    try {
      const sess = await startNewSession();
      setSessionId(sess.session_id);
      setInGame(true);
    } catch (e) {
      console.error("Failed to start session", e);
      alert("Não foi possível conectar ao servidor do Mestre.");
    }
  };

  return (
    <div className="app-container">
      <header>
        <h1>D&D 5e Mestre IA</h1>
      </header>
      <main>
        {!inGame ? (
          <GameSetup onStart={handleStartGame} />
        ) : (
          sessionId && <ChatInterface sessionId={sessionId} />
        )}
      </main>
    </div>
  );
}

export default App;
