import { useState } from 'react';

interface GameSetupProps {
    onStart: (hasCharacter: boolean, hasAdventure: boolean) => void;
}

export function GameSetup({ onStart }: GameSetupProps) {
    const [characterOption, setCharacterOption] = useState<'new' | 'load'>('new');
    const [adventureOption, setAdventureOption] = useState<'new' | 'load'>('new');

    const handleStart = () => {
        // In a real app we would handle file uploads here before starting, or pass the file up.
        // For MVP, we just signal start and handle uploads in Chat/Session.
        // But user asked to ask *before* game starts.
        // "O aplicativo deverá começar o jogo perguntando se o jogador quer criar um novo personagem..."
        // "Se houver um personagem pronto, deverá haver a opção, no aplicativo, de enviar um arquivo (foto, texto, pdf, etc)..."

        onStart(characterOption === 'load', adventureOption === 'load');
    };

    return (
        <div className="setup-container">
            <h2>Configuração do Jogo</h2>

            <div className="option-group">
                <h3>Personagem</h3>
                <label>
                    <input
                        type="radio"
                        name="char"
                        checked={characterOption === 'new'}
                        onChange={() => setCharacterOption('new')}
                    />
                    Criar Novo Personagem
                </label>
                <label>
                    <input
                        type="radio"
                        name="char"
                        checked={characterOption === 'load'}
                        onChange={() => setCharacterOption('load')}
                    />
                    Já tenho uma Ficha de Personagem
                </label>
                {characterOption === 'load' && (
                    <div className="upload-section">
                        <p>Você poderá enviar seu arquivo após o início do jogo (no chat).</p>
                        {/* Placeholder for upload input */}
                    </div>
                )}
            </div>

            <div className="option-group">
                <h3>Aventura</h3>
                <label>
                    <input
                        type="radio"
                        name="adv"
                        checked={adventureOption === 'new'}
                        onChange={() => setAdventureOption('new')}
                    />
                    Criar Nova Aventura
                </label>
                <label>
                    <input
                        type="radio"
                        name="adv"
                        checked={adventureOption === 'load'}
                        onChange={() => setAdventureOption('load')}
                    />
                    Já tenho um Módulo de Aventura
                </label>
            </div>

            <button onClick={handleStart} className="start-btn">Começar Jogo</button>
        </div>
    );
}
