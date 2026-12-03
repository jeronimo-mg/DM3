// src/types.ts
export interface Message {
    role: 'user' | 'assistant';
    content: string;
}

export interface Session {
    session_id: string;
}

export interface ArenaObstacle {
    x: number;
    y: number;
    kind: string;
    label: string;
}

export interface ArenaToken {
    name: string;
    is_player: boolean;
    hp: number;
    max_hp: number;
    ac: number;
    x: number;
    y: number;
    alive: boolean;
    conditions: string[];
}

export interface ArenaState {
    active: boolean;
    round: number;
    grid_width: number;
    grid_height: number;
    terrain_theme: 'tavern' | 'dungeon' | 'forest' | 'urban' | string;
    background_url?: string | null;
    current_actor?: string | null;
    obstacles: ArenaObstacle[];
    tokens: ArenaToken[];
}

export interface ChatResponse {
    response: string;
    selected_context_files: string[];
    map_url?: string;
    arena?: ArenaState | null;
}
