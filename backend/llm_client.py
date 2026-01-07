import os
import google.generativeai as genai
from typing import List

# Configure API Key
# In a real app, use os.environ.get("GEMINI_API_KEY")
# For this scratchpad, I'll set it here or via env.
# The user provided: AIzaSyDEGeFAcn7NaxmAhFy2WEKcTd_rDwCzakI
API_KEY = "AIzaSyDEGeFAcn7NaxmAhFy2WEKcTd_rDwCzakI"
genai.configure(api_key=API_KEY)

# Models
# User asked for:
# - Selector: "gemma-3-12b"
# - DM: "gemma-3-27b"
# Note: Google Gen AI SDK models are usually "gemini-1.5-pro", "gemini-1.5-flash", etc.
# "gemma-3-12b" might be available via Vertex AI Model Garden or specific endpoints.
# If "gemma-3" is not available in standard `genai`, I will use "gemini-1.5-flash" (fast, like 12b?) and "gemini-1.5-pro" (smart, like 27b?) as fallbacks, OR specifically try to request "gemma-..."
# Let's list models to check if needed. But assuming the user knows the model names are valid for this key.
# Actually, `AIza` keys are for Google AI Studio (Gemini API). Gemma is open model. Using Gemma via Gemini API?
# Maybe "google/gemma-3-12b-it"?
# I'll default to the requested names, but wrap in try/except to fallback to Gemini if they don't exist.

SELECTOR_MODEL_NAME = "gemma-2-9b-it" # approximations if 3-12b not out? 
# Wait, user specifically asked for `gemma-3-12b`.
# If I can't use it, I should warn. But for now I'll use the string they gave.
# Actually, I'll use "gemini-2.0-flash-exp" as "Selector" and "gemini-1.5-pro" as "DM" if names fail, keeping the user's logic intact.
# But let's try the user's names.

SELECTOR_MODEL_NAME = "gemini-1.5-flash" # Temporary fallback for 12b role (fast)
DM_MODEL_NAME = "gemini-1.5-pro"    # Temporary fallback for 27b role (smart)

# User's request was very specific: "gemma-3-12b" and "gemma-3-27b".
# If these are available in this environment's mocked API or specific endpoint, I should use them.
# I will define them as constants.

class LLMClient:
    def __init__(self):
        # Initialize models
        # self.selector_model = genai.GenerativeModel(SELECTOR_MODEL_NAME)
        # self.dm_model = genai.GenerativeModel(DM_MODEL_NAME)
        pass

    def list_available_models(self):
        return [m.name for m in genai.list_models()]

    def select_context(self, user_message: str, intro_context: str, all_context_metadata: List[str]) -> List[str]:
        """
        Uses gemma-3-4b to select relevant context files.
        Optimized for speed: 4b is sufficient for retrieval and much faster than 12b.
        """
        # User requested optimization. Switching to 4b model.
        model = genai.GenerativeModel("gemma-3-4b-it") 
        
        prompt = f"""
Você é um Assistente de Mestre de RPG (Dungeons & Dragons).
Temos uma biblioteca de seções do Guia do Mestre 5e.
Seu objetivo é selecionar as seções (nomes de arquivos) mais relevantes para ajudar a responder a mensagem do jogador.

Mensagem do Jogador: "{user_message}"

Contexto de Introdução:
{intro_context[:2000]}...

Seções de Conteúdo Disponíveis:
{chr(10).join(all_context_metadata)}

Retorne estritamente uma lista JSON de nomes de arquivos (ex: ["item_001_introduction.txt", "item_045_combat.txt"]).
Selecione os arquivos mais relevantes (máximo 10), mas apenas se forem úteis.
"""
        # Gemma 3 12b (via API) apparently doesn't support forced JSON mode yet.
        # We rely on the prompt instructing it to return JSON.
        response = model.generate_content(prompt)
        return response.text

    def generate_dm_response(self, user_message: str, selected_context_content: str, character_sheet_content: str = "", chat_history: List[dict] = [], image_data: bytes = None) -> str:
        """
        Uses gemma-3-27b as Dungeon Master.
        Now supports optional image_data (Map) for direct multimodal analysis.
        """
        # User requested gemma-3-27b
        # Note: If passing image directly to this prompt, we would need to change API usage.
        # But here we pass the EXTRACTED text from the sheet.
        model = genai.GenerativeModel("gemma-3-27b-it")
        
        # Format history
        history_text = ""
        # Skip the last message which is the current one (added in main.py already?)
        # Actually main.py adds it to session.history BEFORE calling this.
        # So we should be careful. user_message is passed explicitly.
        # Let's iterate history up to the second to last.
        
        for msg in chat_history:
             role = "Jogador" if msg['role'] == 'user' else "Mestre"
             content = msg['content']
             # If this is the EXACT same message as user_message and at the end, skip it to avoid double prompt
             if role == "Jogador" and content == user_message and msg == chat_history[-1]:
                 continue
             history_text += f"{role}: {content}\n\n"

        prompt = f"""
        Você é o Mestre (Dungeon Master) de um jogo de D&D 5ª Edição.
        Use o contexto abaixo do Guia do Mestre para informar suas regras ou narração.
        Responda sempre em Português do Brasil. Mantenha um tom imersivo e útil.
        
        INSTRUÇÕES CRITICAS DE MAPA E NARRATIVA:
        1. PRECISÃO ESPACIAL: Se houver uma imagem de mapa anexada, olhe atentamente. O Norte é o topo. Respeite a posição relativa das cidades e terrenos. NÃO invente que algo está ao Norte se estiver a Leste.
        2. AÇÃO IMEDIATA: NÃO comece com uma descrição geográfica ("O mapa mostra..."). Comece DIRETAMENTE na cena ou diálogo atual. O mapa serve de contexto, não de roteiro de leitura.
        3. LOCAIS REAIS: Cite apenas nomes de cidades/locais que você vê escritos no mapa. Pequenos locais (fazendas, clareiras) podem ser inventados para colorir a cena, mas Grandes Marcos devem existir.
        4. CENÁRIO MEDIEVAL: Estamos em D&D 5e (Fantasia Medieval). NÃO EXISTEM RIFLES, ARMAS DE FOGO, MOTORES ou tecnologia moderna. Use apenas espadas, arcos, bestas e magia.
        5. COMBATE: Se a cena evoluir para um combate físico inevitável, escreva no final da sua resposta a tag: [COMBAT_START]. Isso ativará o sistema de dados.
        
        Ficha do Personagem (se houver):
        {character_sheet_content}
        
        Contexto (Regras/Lore):
        {selected_context_content}
        
        Histórico da Conversa:
        {history_text}
        
        Jogador: {user_message}
        
        Mestre:
        """
        
        parts = [prompt]
        if image_data:
            print("🗺️ [LLM] Anexando imagem do mapa ao prompt do Mestre...")
            parts.append({
                "mime_type": "image/png",
                "data": image_data
            })
            # Add instruction to look at map
            parts.append("\n(Um mapa visual da região foi anexado. Use-o para descrever nomes de cidades e geografia com precisão.)")
            
        response = model.generate_content(parts)
        return response.text

    def analyze_character_sheet(self, image_data: bytes, mime_type: str) -> str:
        """
        Uses a Vision model to extract text from character sheet image.
        Validated: Gemma-3-27b-it SUPPORTS vision input!
        """
        model = genai.GenerativeModel("gemma-3-27b-it")
        
        prompt = "Analise esta imagem de ficha de personagem de D&D. Extraia: Nome, Raça, Classe, Nível, Atributos principais e Equipamentos. Retorne um resumo em texto."
        
        image_part = {
            "mime_type": mime_type,
            "data": image_data
        }
        
        try:
            response = model.generate_content([prompt, image_part])
            return response.text
        except Exception as e:
            return f"Erro ao ler imagem: {str(e)}"

    def analyze_map_image(self, image_data: bytes) -> str:
        """
        Uses gemma-3-12b-it (Vision) to analyze a generated map.
        Extracts location names and geography to inform the DM.
        """
        # User requested 4b or 12b for speed. Using 12b for decent vision.
        # Fallback to gemini-1.5-flash if needed (mapped via SDK).
        model = genai.GenerativeModel("gemma-3-12b-it")
        
        prompt = """
        Analise este mapa de fantasia (RPG).
        Liste os nomes de locais visíveis (Cidades, Vilas, Regiões, Ilhas).
        Descreva brevemente a geografia (Biomas, Rios, Formato).
        Seja conciso.
        Exemplo de saída:
        "Mapa das Ilhas Amrod. Contém: Cidade de Emberhill, Vila de Wyrmhall. Bioma principal: Floresta temperada e planícies. Presença de montanhas ao sul (Skyridge)."
        """
        
        image_part = {
            "mime_type": "image/png",
            "data": image_data
        }
        
        try:
            response = model.generate_content([prompt, image_part])
            return response.text
        except Exception as e:
            print(f"Vision Analysis Failed: {e}")
            return "Mapa gerado (análise visual indisponível)."

    def generate_map_json(self, narrative_context: str) -> str:
        """
        Uses gemma-3-12b to design a map based on the narrative.
        Returns JSON string or empty string if no map needed.
        """
        model = genai.GenerativeModel("gemma-3-12b-it")
        
        prompt = f"""
Você é um Arquiteto de Masmorras D&D.
Analise a narração do Mestre abaixo.
Se ela descrever um MAPA (Local, Geografia, Masmorra), USE A OPÇÃO HÍBRIDA (JSON).
Se ela descrever uma CENA (Personagem, Item, Paisagem sem grid), gere um PROMPT DE IMAGEM (IMG_PROMPT).

Narração:
"{narrative_context}"

Se NÃO precisar de visualização, retorne "NO_VISUAL".

OPÇÃO CIDADES/VILAS (ROBÔ - Watabou):
Se for uma CIDADE ou VILA:
Gere um JSON:
{{
  "type": "watabou_city",
  "style": "small"
}}

OPÇÃO REGIÃO/MUNDO (ROBÔ - Perilous):
Se for um MAPA MUNDI ou REGIÃO:
OU se um personagem MOSTRAR UM MAPA / DIZER "VEJA AQUI NO MAPA" (PRIORIDADE MÁXIMA):
(Mesmo que mencione uma cidade, se estiver mostrando NO MAPA, é Região)
{{ "type": "watabou_region" }}

OPÇÃO MASMORRA/INTERIOR (ROBÔ - OPD):
Se for uma MASMORRA, CAVERNA ou INTERIOR:
{{ "type": "watabou_dungeon" }}

OPÇÃO SELVAGEM/NATUREZA (ROBÔ - Mapgen4):
Se for FLORESTA, DESERTO ou ÁREA SELVAGEM:
{{ "type": "mapgen4_wild" }}

OPÇÃO HÍBRIDA (OUTROS):
Se precisar de UM MAPA ESPECÍFICO COM LEGENDAS:
(Use apenas se não se encaixar nos tipos acima, mas evite gerar imagem de fundo)
Gere um JSON com este formato:
{{
  "type": "hybrid",
  "overlay": {{
      "title": "Nome do Local",
      "grid_width": 20, "grid_height": 20,
      "scale_unit": "km", "scale_value": 10,
      "labels": [ {{"x": 10, "y": 10, "text": "Nome Cidade"}} ],
      "icons": [ {{"type": "marker", "x": 5, "y": 5}} ]
  }}
}}

Se for apenas uma CENA VISUAL ou ARTE (sem mapa), RETORNE "NO_VISUAL".
NÃO gere IMG_PROMPT.
"""
        try:
            response = model.generate_content(prompt)
            text = response.text.replace("```json", "").replace("```", "").strip()
            if "NO_VISUAL" in text or "NO_MAP" in text:
                return ""
            return text
            return text
        except Exception as e:
            print(f"Map Gen Error: {e}")
            return ""
