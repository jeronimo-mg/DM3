import { useState } from 'react';
import { API_BASE } from '../api';
import type { ArenaState, ArenaToken } from '../types';

interface TacticalArenaProps {
    arena: ArenaState;
    onMoveTile: (x: number, y: number) => void;
    onQuickCommand: (cmd: string) => void;
    disabled?: boolean;
}

const OBSTACLE_ICON: Record<string, string> = {
    table: '🪑',
    barrel: '🪵',
    pillar: '🏛️',
    tree: '🌲',
    rock: '🪨',
};

const THEME_LABELS: Record<string, string> = {
    tavern: 'Taverna',
    dungeon: 'Masmorra',
    forest: 'Floresta',
    urban: 'Urbano',
};

export function TacticalArena({
    arena,
    onMoveTile,
    onQuickCommand,
    disabled = false,
}: TacticalArenaProps) {
    const [collapsed, setCollapsed] = useState(false);

    const playerToken = arena.tokens.find((t) => t.is_player);
    const resolvedBg = arena.background_url
        ? arena.background_url.startsWith('/')
            ? `${API_BASE}${arena.background_url}`
            : arena.background_url
        : null;

    const getInitials = (name: string) =>
        name
            .split(' ')
            .map((w) => w[0])
            .join('')
            .slice(0, 2)
            .toUpperCase();

    const handleTileClick = (x: number, y: number, tokenHere?: ArenaToken, hasObstacle?: boolean) => {
        if (disabled || !arena.active) return;
        if (tokenHere && !tokenHere.is_player && tokenHere.alive) {
            onQuickCommand(`atacar ${tokenHere.name}`);
            return;
        }
        if (!tokenHere && !hasObstacle) {
            onMoveTile(x, y);
        }
    };

    return (
        <div className={`tactical-arena theme-${arena.terrain_theme}`}>
            <div className="arena-header">
                <div className="arena-title">
                    <span>⚔️ Arena Tática ({THEME_LABELS[arena.terrain_theme] || 'Combate'})</span>
                    <span className="arena-badge">Rodada {arena.round}</span>
                    {arena.current_actor && arena.active && (
                        <span className="arena-turn">Turno: {arena.current_actor}</span>
                    )}
                    {!arena.active && <span className="arena-badge ended">Combate Encerrado</span>}
                </div>
                <div className="arena-controls">
                    {arena.active && (
                        <>
                            <button
                                type="button"
                                className="arena-btn"
                                disabled={disabled}
                                onClick={() => onQuickCommand('esquiva')}
                            >
                                🛡️ Esquiva
                            </button>
                            <button
                                type="button"
                                className="arena-btn"
                                disabled={disabled}
                                onClick={() => onQuickCommand('correr')}
                            >
                                🏃 Correr
                            </button>
                        </>
                    )}
                    <button
                        type="button"
                        className="arena-btn"
                        onClick={() => setCollapsed((c) => !c)}
                    >
                        {collapsed ? '🔽 Expandir' : '🔼 Recolher'}
                    </button>
                </div>
            </div>

            {!collapsed && (
                <>
                    <div
                        className="arena-grid-wrapper"
                        style={
                            resolvedBg
                                ? {
                                      backgroundImage: `linear-gradient(rgba(15, 23, 42, 0.72), rgba(15, 23, 42, 0.72)), url(${resolvedBg})`,
                                      backgroundSize: 'cover',
                                      backgroundPosition: 'center',
                                  }
                                : undefined
                        }
                    >
                        <div
                            className="arena-grid"
                            style={{
                                gridTemplateColumns: `repeat(${arena.grid_width}, minmax(34px, 1fr))`,
                            }}
                        >
                            {Array.from({ length: arena.grid_height }).map((_, y) =>
                                Array.from({ length: arena.grid_width }).map((__, x) => {
                                    const obs = arena.obstacles.find((o) => o.x === x && o.y === y);
                                    const tok = arena.tokens.find((t) => t.x === x && t.y === y);
                                    const coord = `${String.fromCharCode(65 + x)}${y + 1}`;
                                    const dist = playerToken
                                        ? Math.abs(playerToken.x - x) + Math.abs(playerToken.y - y)
                                        : 99;
                                    const canMove =
                                        arena.active && !disabled && !obs && !tok && dist > 0 && dist <= 6;

                                    return (
                                        <div
                                            key={`${x}-${y}`}
                                            className={`arena-tile ${obs ? 'has-obstacle' : ''} ${canMove ? 'reachable' : ''}`}
                                            title={
                                                tok
                                                    ? `${tok.name} (PV ${tok.hp}/${tok.max_hp}, CA ${tok.ac})`
                                                    : obs
                                                      ? `${obs.label} (${coord})`
                                                      : `Casa ${coord}`
                                            }
                                            onClick={() => handleTileClick(x, y, tok, Boolean(obs))}
                                        >
                                            <span className="tile-coord">{coord}</span>
                                            {obs && (
                                                <span className="tile-obstacle">
                                                    {OBSTACLE_ICON[obs.kind] || '⬛'}
                                                </span>
                                            )}
                                            {tok && (
                                                <div
                                                    className={`arena-token ${tok.is_player ? 'player' : 'enemy'} ${
                                                        !tok.alive ? 'dead' : ''
                                                    } ${arena.current_actor === tok.name ? 'active-turn' : ''}`}
                                                >
                                                    <span className="token-initials">
                                                        {tok.alive ? getInitials(tok.name) : '💀'}
                                                    </span>
                                                    <div className="token-hp-bar">
                                                        <div
                                                            className="token-hp-fill"
                                                            style={{
                                                                width: `${Math.max(0, Math.min(100, (tok.hp / Math.max(1, tok.max_hp)) * 100))}%`,
                                                            }}
                                                        />
                                                    </div>
                                                </div>
                                            )}
                                        </div>
                                    );
                                })
                            )}
                        </div>
                    </div>
                    <div className="arena-legend">
                        <span>🔵 Você (clique numa casa verde para mover, 1 casa = 1,5m)</span>
                        <span>🔴 Inimigo (clique no token para atacar)</span>
                    </div>
                </>
            )}
        </div>
    );
}
