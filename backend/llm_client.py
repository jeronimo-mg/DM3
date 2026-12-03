import json
import os
import time
from typing import List, Optional

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

from .paths import get_env_path

DM_MODEL = os.environ.get("DM_MODEL", "gemini-4-hydrogen")
DM_FALLBACK_MODELS = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]
DECISION_MODEL = os.environ.get("DECISION_MODEL", "gemini-decision-1")
DECISION_FALLBACK_MODELS = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]


class AttackSchema(BaseModel):
    name: str = Field(description="Nome do ataque ou arma")
    bonus: int = Field(description="Bonus de ataque (ex: 5 para +5)")
    damage: str = Field(description="Formula de dano (ex: 1d8+3)")


class CombatantSchema(BaseModel):
    name: str = Field(description="Nome do combatente")
    hp: int = Field(description="Pontos de vida maximos/atuais")
    ac: int = Field(description="Classe de Armadura (CA)")
    dex_mod: int = Field(description="Modificador de Destreza para iniciativa")
    attacks: List[AttackSchema] = Field(default_factory=list)


class CombatSetupSchema(BaseModel):
    player: CombatantSchema
    enemies: List[CombatantSchema]
    terrain_theme: str = Field(
        default="dungeon",
        description="Tema do local de combate: 'tavern', 'dungeon', 'forest' ou 'urban'",
    )


class LLMClient:
    def __init__(self):
        self._client: Optional[genai.Client] = None
        self._decision_client: Optional[genai.Client] = None

    def _ensure_env_loaded(self):
        env_path = get_env_path()
        if env_path.exists():
            load_dotenv(dotenv_path=env_path, override=False)

    def _get_api_key(self) -> str:
        self._ensure_env_loaded()
        api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY nao configurada. Preencha o arquivo .env ao lado do executavel."
            )
        return api_key

    def _get_client(self) -> genai.Client:
        api_key = self._get_api_key()
        if self._client is None:
            self._client = genai.Client(
                api_key=api_key,
                http_options=types.HttpOptions(timeout=60000),
            )
        return self._client

    def _get_decision_client(self) -> genai.Client:
        api_key = self._get_api_key()
        if self._decision_client is None:
            self._decision_client = genai.Client(
                api_key=api_key,
                http_options=types.HttpOptions(api_version="v1beta", timeout=30000),
            )
        return self._decision_client

    def _generate_with_fallback(
        self, contents: list, config: Optional[types.GenerateContentConfig] = None
    ):
        """
        Tenta o modelo principal (gemini-4-hydrogen) com retry em caso de 503/504/429,
        e faz fallback automatico para gemini-3.8-flash / gemini-3.5-flash-lite.
        """
        client = self._get_client()
        candidates = [DM_MODEL] + [m for m in DM_FALLBACK_MODELS if m != DM_MODEL]
        last_error: Optional[Exception] = None

        for idx, model_name in enumerate(candidates):
            attempts = 2 if idx == 0 else 1
            for attempt in range(attempts):
                try:
                    kwargs = {"model": model_name, "contents": contents}
                    if config is not None:
                        kwargs["config"] = config
                    return client.models.generate_content(**kwargs)
                except Exception as e:
                    last_error = e
                    err_str = str(e)
                    is_transient = any(
                        code in err_str
                        for code in (
                            "503",
                            "UNAVAILABLE",
                            "504",
                            "DEADLINE_EXCEEDED",
                            "429",
                            "RESOURCE_EXHAUSTED",
                            "high demand",
                        )
                    )
                    print(f"[LLM] Modelo {model_name} falhou (tentativa {attempt + 1}): {err_str[:180]}")
                    if not is_transient:
                        raise
                    if attempt < attempts - 1:
                        time.sleep(1.5)

        if last_error:
            raise last_error
        raise RuntimeError("Nenhum modelo disponivel para gerar resposta.")

    def _generate_decision_with_fallback(self, prompt: str) -> str:
        """
        Tenta gemini-decision-1 (v1beta) e faz fallback para gemini-3.8-flash / gemini-3.5-flash-lite.
        """
        decision_client = self._get_decision_client()
        try:
            response = decision_client.models.generate_content(
                model=DECISION_MODEL,
                contents=prompt,
            )
            return (response.text or "").strip()
        except Exception as e:
            print(f"[LLM] {DECISION_MODEL} falhou, usando fallback: {e}")

        fb_client = self._get_client()
        for fb_model in DECISION_FALLBACK_MODELS:
            try:
                response = fb_client.models.generate_content(
                    model=fb_model,
                    contents=prompt,
                )
                return (response.text or "").strip()
            except Exception as fb_e:
                print(f"[LLM] Fallback Decision ({fb_model}) falhou: {fb_e}")
        return ""

    def select_context(
        self,
        user_message: str,
        intro_context: str,
        all_context_metadata: List[str],
    ) -> List[str]:
        """
        Papel do Bibliotecario: usa Gemini Decisions (com fallback para 3.8 Flash / 3.5 Flash Lite)
        para selecionar apenas os arquivos relevantes de contexts/item_*.txt.
        """
        if not all_context_metadata:
            return []

        prompt = f"""Você é o Bibliotecário de um Mestre de RPG (D&D 5e).
Temos uma biblioteca de seções do Guia do Mestre em arquivos separados.
Selecione APENAS os nomes de arquivos mais relevantes para ajudar a responder a mensagem do jogador (máximo 6 arquivos).
Se a mensagem for apenas conversa/roleplay simples sem necessidade de regras específicas, retorne [].

Mensagem do Jogador: "{user_message}"

Introdução:
{intro_context[:1200]}

Arquivos Disponíveis:
{chr(10).join(all_context_metadata)}

Retorne ESTRITAMENTE uma lista JSON de strings (ex: ["item_045_combate.txt"]). Sem markdown ou texto extra."""

        raw = self._generate_decision_with_fallback(prompt)
        if not raw:
            return []

        clean = raw.replace("```json", "").replace("```", "").strip()
        try:
            parsed = json.loads(clean)
            if isinstance(parsed, list):
                return [str(x) for x in parsed[:6]]
        except Exception as e:
            print(f"[LLM] Falha ao parsear JSON do Bibliotecario: {e} | raw={clean[:120]}")
        return []

    def generate_dm_response(
        self,
        user_message: str,
        selected_context_content: str = "",
        character_sheet_content: str = "",
        chat_history: List[dict] = None,
        image_data: Optional[bytes] = None,
    ) -> str:
        """
        Usa gemini-4-hydrogen (com fallback para gemini-3.8-flash / gemini-3.5-flash-lite)
        como Mestre de D&D 5e com contexto selecionado pelo Bibliotecario e suporte multimodal.
        """
        chat_history = chat_history or []

        history_text = ""
        for idx, msg in enumerate(chat_history):
            role = "Jogador" if msg["role"] == "user" else "Mestre"
            content = msg["content"]
            if (
                role == "Jogador"
                and content == user_message
                and idx == len(chat_history) - 1
            ):
                continue
            history_text += f"{role}: {content}\n\n"

        prompt = f"""Você é o Mestre (Dungeon Master) de um jogo de D&D 5ª Edição.
Use o contexto selecionado do Guia do Mestre abaixo para informar suas regras e narração.
Responda sempre em Português do Brasil. Mantenha um tom imersivo e útil.

INSTRUÇÕES CRÍTICAS DE MAPA E NARRATIVA:
1. PRECISÃO ESPACIAL: Se houver uma imagem de mapa anexada, olhe atentamente. O Norte é o topo. Respeite a posição relativa das cidades e terrenos. NÃO invente que algo está ao Norte se estiver a Leste.
2. AÇÃO IMEDIATA: NÃO comece com uma descrição geográfica ("O mapa mostra..."). Comece DIRETAMENTE na cena ou diálogo atual.
3. LOCAIS REAIS: Cite apenas nomes de cidades/locais que você vê escritos no mapa. Pequenos locais podem ser inventados para colorir a cena, mas Grandes Marcos devem existir.
4. CENÁRIO MEDIEVAL: Estamos em D&D 5e (Fantasia Medieval). NÃO EXISTEM RIFLES, ARMAS DE FOGO, MOTORES ou tecnologia moderna. Use apenas espadas, arcos, bestas e magia.
5. COMBATE: Se a cena evoluir para um combate físico inevitável, escreva no final da sua resposta a tag: [COMBAT_START]. Isso ativará o sistema de dados.

Ficha do Personagem (se houver):
{character_sheet_content or "Nenhuma ficha enviada."}

Contexto (Regras/Lore):
{selected_context_content}

Histórico da Conversa:
{history_text}

Jogador: {user_message}

Mestre:"""

        contents: list = [prompt]

        if image_data:
            print("🗺️ [LLM] Anexando imagem do mapa ao prompt do Mestre...")
            contents.append(
                types.Part.from_bytes(data=image_data, mime_type="image/png")
            )
            contents.append(
                "\n(Um mapa visual da região foi anexado. Use-o para descrever nomes de cidades e geografia com precisão.)"
            )

        response = self._generate_with_fallback(contents)
        return response.text or ""

    def analyze_character_sheet(self, image_data: bytes, mime_type: str) -> str:
        """Extrai resumo da ficha de personagem a partir de imagem ou PDF."""
        prompt = (
            "Analise esta ficha de personagem de D&D 5e. "
            "Extraia: Nome, Raça, Classe, Nível, PV (HP), CA (AC), "
            "Atributos principais, Ataques/Magias e Equipamentos. "
            "Retorne um resumo claro em Português."
        )
        try:
            response = self._generate_with_fallback(
                [
                    prompt,
                    types.Part.from_bytes(data=image_data, mime_type=mime_type),
                ]
            )
            return response.text or ""
        except Exception as e:
            return f"Erro ao ler ficha: {str(e)}"

    def generate_map_json(self, narrative_context: str) -> str:
        """
        Usa Gemini Decisions (com fallback para 3.8 Flash / 3.5 Flash Lite) como Arquiteto de Mapas.
        Retorna JSON ou 'NO_VISUAL'.
        """
        prompt = f"""Você é um Arquiteto de Masmorras D&D.
Analise a mensagem/narração abaixo e decida se um mapa deve ser gerado.

Mensagem:
"{narrative_context}"

Se NÃO precisar de mapa, retorne exatamente: NO_VISUAL

Se precisar de mapa, retorne APENAS um JSON válido (sem markdown):
- Cidade ou vila: {{"type": "watabou_city", "style": "small"}}
- Mapa mundi, região ou alguém mostrando um mapa: {{"type": "watabou_region"}}
- Masmorra, caverna ou interior: {{"type": "watabou_dungeon"}}
- Floresta, deserto ou área selvagem: {{"type": "mapgen4_wild"}}
"""
        raw = self._generate_decision_with_fallback(prompt)
        if not raw:
            return "NO_VISUAL"
        return raw.replace("```json", "").replace("```", "").strip()

    def extract_combat_setup(
        self, narrative_context: str, character_sheet: str = ""
    ) -> Optional[dict]:
        """
        Extrai dinamicamente os dados do jogador e inimigos usando Structured Outputs.
        """
        prompt = f"""Com base na narração de combate e na ficha do personagem abaixo,
extraia os estatutos de D&D 5e para iniciar o combate por turnos.
Se algum valor do jogador não estiver explícito na ficha, estime de forma justa para um aventureiro nível 1-3.

Ficha do Personagem:
{character_sheet or "Aventureiro padrão (Dorn, Guerreiro, PV 30, CA 16, Des +1, Machado de Batalha +5, 1d8+3)"}

Narração da Cena:
{narrative_context}
"""
        try:
            response = self._generate_with_fallback(
                [prompt],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=CombatSetupSchema,
                ),
            )
            if response.parsed:
                return response.parsed.model_dump()
            if response.text:
                return json.loads(response.text)
        except Exception as e:
            print(f"[LLM] Falha ao extrair combate estruturado: {e}")
        return None
