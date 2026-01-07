// src/types.ts
export interface Message {
    role: 'user' | 'assistant';
    content: string;
}

export interface Session {
    session_id: string;
}

export interface ChatResponse {
    response: string;
    selected_context_files: string[];
    map_url?: string;
}
