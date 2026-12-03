import type { ChatResponse, Session } from './types';

export const API_BASE =
    typeof window !== 'undefined' && window.location.port === '5173'
        ? 'http://localhost:8000'
        : '';

export async function startNewSession(): Promise<Session> {
    const res = await fetch(`${API_BASE}/session/new`, {
        method: 'POST'
    });
    return res.json();
}

export async function sendMessage(sessionId: string, message: string): Promise<ChatResponse> {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 180000);
    try {
        const res = await fetch(`${API_BASE}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ session_id: sessionId, message }),
            signal: controller.signal
        });
        if (!res.ok) throw new Error('Failed to send message');
        return res.json();
    } finally {
        clearTimeout(timeoutId);
    }
}

export async function uploadFile(sessionId: string, file: File, type: 'character' | 'adventure'): Promise<any> {
    const formData = new FormData();
    formData.append('session_id', sessionId);
    formData.append('file', file);

    // Endpoint depends on type, but for now we only have /upload/character
    // We can add /upload/adventure to backend if needed, or share endpoint.
    // Backend has /upload/character.
    const endpoint = type === 'character' ? '/upload/character' : '/upload/character'; // Reusing for MVP

    const res = await fetch(`${API_BASE}${endpoint}`, {
        method: 'POST',
        body: formData
    });
    return res.json();
}

export async function movePlayer(
    sessionId: string,
    x: number,
    y: number
): Promise<{ ok: boolean; message: string; arena: import('./types').ArenaState }> {
    const res = await fetch(`${API_BASE}/combat/move`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: sessionId, x, y })
    });
    if (!res.ok) throw new Error('Failed to move');
    return res.json();
}
