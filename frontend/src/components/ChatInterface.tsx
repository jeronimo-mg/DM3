import { useState, useRef, useEffect } from 'react';
import { API_BASE, movePlayer, sendMessage, uploadFile } from '../api';
import type { ArenaState, Message } from '../types';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { TacticalArena } from './TacticalArena';

interface ChatInterfaceProps {
    sessionId: string;
}

export function ChatInterface({ sessionId }: ChatInterfaceProps) {
    const [history, setHistory] = useState<Message[]>([
        { role: 'assistant', content: "Bem-vindo, viajante. Eu sou o Mestre da Masmorra. Quem é você e o que procura?" }
    ]);
    const [input, setInput] = useState('');
    const [loading, setLoading] = useState(false);
    const messagesEndRef = useRef<HTMLDivElement>(null);

    const [mapUrl, setMapUrl] = useState<string | null>(null);
    const [showMap, setShowMap] = useState(false);
    const [arena, setArena] = useState<ArenaState | null>(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(scrollToBottom, [history]);

    const handleSendText = async (textToSend: string) => {
        if (!textToSend.trim() || loading) return;

        const userMsg = { role: 'user' as const, content: textToSend };
        setHistory(prev => [...prev, userMsg]);
        setLoading(true);

        try {
            const res = await sendMessage(sessionId, textToSend);
            setHistory(prev => [...prev, { role: 'assistant', content: res.response }]);
            if (res.map_url) {
                const resolvedUrl = res.map_url.startsWith('/')
                    ? `${API_BASE}${res.map_url}`
                    : res.map_url;
                setMapUrl(resolvedUrl);
            }
            if (res.arena !== undefined) {
                setArena(res.arena);
            }
        } catch (_e) {
            setHistory(prev => [...prev, { role: 'assistant', content: "Erro ao comunicar com o Mestre." }]);
        } finally {
            setLoading(false);
        }
    };

    const handleSend = async () => {
        if (!input.trim()) return;
        const currentInput = input;
        setInput('');
        await handleSendText(currentInput);
    };

    const handleMoveTile = async (x: number, y: number) => {
        try {
            const res = await movePlayer(sessionId, x, y);
            setArena(res.arena);
            if (!res.ok) {
                setHistory(prev => [...prev, { role: 'assistant', content: res.message }]);
            }
        } catch (_e) {
            setHistory(prev => [...prev, { role: 'assistant', content: "Erro ao mover token na arena." }]);
        }
    };

    const handleKeyPress = (e: React.KeyboardEvent) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSend();
        }
    };

    const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files[0]) {
            const file = e.target.files[0];
            alert(`Enviando ${file.name}...`);
            try {
                await uploadFile(sessionId, file, 'character');
                setHistory(prev => [...prev, { role: 'assistant', content: `[Sistema] Arquivo recebido: ${file.name}` }]);
            } catch (_e) {
                alert("Falha no envio");
            }
        }
    };

    return (
        <div className="chat-container">
            {mapUrl && (
                <button
                    className="map-toggle-btn"
                    onClick={() => setShowMap(true)}
                    title="Abrir Mapa"
                >
                    🗺️ Mapa
                </button>
            )}

            {showMap && mapUrl && (
                <div className="map-modal-overlay" onClick={() => setShowMap(false)}>
                    <div className="map-modal-content" onClick={e => e.stopPropagation()}>
                        <button className="map-close-btn" onClick={() => setShowMap(false)}>✖</button>
                        <img src={mapUrl} alt="Mapa da Região" />
                    </div>
                </div>
            )}

            {arena && (
                <TacticalArena
                    arena={arena}
                    onMoveTile={handleMoveTile}
                    onQuickCommand={handleSendText}
                    disabled={loading}
                />
            )}

            <div className="messages">
                {history.map((msg, i) => (
                    <div key={i} className={`message ${msg.role}`}>
                        <div className="content">
                            <ReactMarkdown remarkPlugins={[remarkGfm]}>{msg.content}</ReactMarkdown>
                        </div>
                    </div>
                ))}
                {loading && <div className="message assistant"><div className="content">Pensando...</div></div>}
                <div ref={messagesEndRef} />
            </div>

            <div className="input-area">
                <div className="toolbar">
                    <label className="upload-btn">
                        📎 Enviar Ficha
                        <input type="file" onChange={handleFileUpload} hidden />
                    </label>
                </div>
                <textarea
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyDown={handleKeyPress}
                    placeholder="O que você faz?"
                />
                <button onClick={handleSend} disabled={loading}>Enviar</button>
            </div>
        </div>
    );
}
