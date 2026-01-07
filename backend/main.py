import sys
import asyncio

# CRITICAL: Enforce ProactorEventLoop on Windows for Playwright + Uvicorn
if sys.platform == 'win32':
    try:
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    except Exception:
        pass

from fastapi import FastAPI, UploadFile, File, HTTPException, Body, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import json
import shutil
import time
import uuid
from typing import List, Optional
import base64

from .state_manager import StateManager
from .llm_client import LLMClient

app = FastAPI()

# CORS
from fastapi.staticfiles import StaticFiles

# ...

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Maps Directory
MAPS_DIR = "generated_maps"
if not os.path.exists(MAPS_DIR):
    os.makedirs(MAPS_DIR)
app.mount("/maps", StaticFiles(directory=MAPS_DIR), name="maps")

# Services
state_manager = StateManager()
llm_client = LLMClient()

# Load Metadata Context once
CONTEXT_DIR = "contexts"
INTRO_FILE = os.path.join(CONTEXT_DIR, "main_intro.txt")
try:
    with open(INTRO_FILE, "r", encoding="utf-8") as f:
        INTRO_CONTEXT = f.read()
except FileNotFoundError:
    INTRO_CONTEXT = "Error: Intro context not found."

# Load List of Context Items for Selector
CONTEXT_ITEMS_METADATA = []
if os.path.exists(CONTEXT_DIR):
    for f in os.listdir(CONTEXT_DIR):
        if f.startswith("item_"):
            CONTEXT_ITEMS_METADATA.append(f) # Just filenames for now, or read first line?

class ChatRequest(BaseModel):
    session_id: str
    message: str

class InitRequest(BaseModel):
    has_character: bool
    has_adventure: bool

# Background Task Function
async def background_map_generation(session_id: str):
    """Generates the initial region map in background."""
    print(f"🌍 [Background] Iniciando geração de mapa preliminar para {session_id}...")
    session = state_manager.get_session(session_id)
    if not session:
        return
    
    session.map_status = "generating"
    try:
        from .map_automation import MapAutomator
        automator = MapAutomator()
        # Default to REGION map for start of game
        data_url = await automator.generate_map("region")
        
        if data_url:
            # Save
            header, encoded = data_url.split(",", 1)
            img_data = base64.b64decode(encoded)
            filename = f"auto_region_{uuid.uuid4().hex[:6]}.png"
            filepath = os.path.join(MAPS_DIR, filename)
            
            with open(filepath, "wb") as f:
                f.write(img_data)
                
            server_url = "http://localhost:8000"
            visual_url = f"{server_url}/maps/{filename}"
            
            session.cached_map_url = visual_url
            # Store local path to load bytes later for DM
            session.extra_data = getattr(session, "extra_data", {})
            session.extra_data["map_path"] = filepath
            
            # SPLIT: We simply mark it as ready. We do NOT analyze it here.
            # We will send the image bytes directly to 27b.
            session.map_status = "ready"
            print(f"✅ [Background] Mapa pronto (Físico): {filepath}")
        else:
            session.map_status = "failed"
            
    except Exception as e:
        session.map_status = "failed"
        print(f"❌ [Background] Falha ao gerar mapa inicial: {e}")


@app.post("/session/new")
async def new_session(background_tasks: BackgroundTasks):
    s_id = state_manager.create_session()
    # Trigger background map generation immediately
    background_tasks.add_task(background_map_generation, s_id)
    return {"session_id": s_id}

@app.post("/chat")
async def chat(req: ChatRequest, background_tasks: BackgroundTasks):
    session = state_manager.get_session(req.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    # 1. Add User Message
    session.add_message("user", req.message)
    
    # --- COMBAT CHECK ---
    if session.combat_engine.active:
        combat_res = session.combat_engine.handle_player_input(req.message)
        if combat_res != "UNKNOWN_ACTION":
            session.add_message("assistant", combat_res)
            # Re-send cached map if available (so button doesn't disappear)
            return {
                "response": combat_res, 
                "selected_context_files": [], 
                "map_url": session.cached_map_url
            }
        
        # If Unknown, handoff to LLM, but maybe preamble?
        # For now, just let LLM handle "Improvisation"
        pass
    # ---------------------
    
    # 2. Select Context (Gemma 12b)
    try:
        t0 = time.time()
        selected_files_json = llm_client.select_context(req.message, INTRO_CONTEXT, CONTEXT_ITEMS_METADATA)
        t1 = time.time()
        print(f"⏱️ [12b] Tempo de Seleção de Contexto: {t1 - t0:.2f}s")
    except Exception as e:
        print(f"LLM Selector Error: {e}")
        return {"response": f"[Erro no Sistema] Falha ao consultar o Bibliotecário (12b): {str(e)}", "selected_context_files": []}
    
    selected_content = ""
    try:
        # Heavily simplify parsing - assume LLM returns valid JSON list of strings
        # Cleanup markdown code blocks if present
        clean_json = selected_files_json.replace("```json", "").replace("```", "").strip()
        files = json.loads(clean_json)
        
        # Limit context to avoid hitting Free Tier limits (15k tokens/min).
        # We'll aim for ~10k tokens max safely.
        # Approx 1 token = 4 chars. So 40,000 chars.
        MAX_CHARS = 35000 
        current_chars = len(INTRO_CONTEXT)
        
        for filename in files:
            if current_chars >= MAX_CHARS:
                break
                
            path = os.path.join(CONTEXT_DIR, filename)
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()
                    if current_chars + len(content) < MAX_CHARS:
                        selected_content += f"--- {filename} ---\n{content}\n\n"
                        current_chars += len(content)
                    else:
                        # Add partial if needed or just skip
                        pass
    except Exception as e:
        print(f"Error parsing context selection: {e}")
        # selected_content = "Error loading specific context. Using general knowledge."
        # Don't crash here, just proceed with empty/intro context
    
    
    # 3. Architect & Map Handling
    map_context_description = ""
    visual_markdown_to_append = ""
    map_bytes_for_dm = None
    
    # CHECK CACHE FIRST: If session has a generated map, prepare it for DM
    if hasattr(session, "extra_data") and "map_path" in session.extra_data:
        map_path = session.extra_data["map_path"]
        if os.path.exists(map_path):
            try:
                with open(map_path, "rb") as img_f:
                    map_bytes_for_dm = img_f.read()
                print("⚡ [Main] Imagem do mapa carregada para envio ao Mestre (Multimodal).")
                # Also prepare visual append just in case
                if session.cached_map_url:
                    visual_markdown_to_append = f"\n\n![Mapa da Região]({session.cached_map_url})\n*Mapa Regional (Pré-Gerado)*"
            except Exception as e:
                print(f"Error loading cached map: {e}")

    # Only consult Architect if we DON'T have a map yet (or forcing specific types? Let's rely on Start Map for now)
    # If the user asks for a Dungeon map specifically, the Architect logic below handles it.
    
    try:
        # We still consult Architect to see if user wants a NEW map (e.g. Dungeon)
        # But if it returns "watabou_region" and we have one, we ignore it (covered above)
        architect_output = llm_client.generate_map_json(req.message)
        
        if architect_output and "NO_VISUAL" not in architect_output:
            if "{" in architect_output:
                data = json.loads(architect_output)
                map_type = data.get("type", "")
                
                # Check for cached Region Map override
                if map_type == "watabou_region" and map_bytes_for_dm:
                     # Already handled above
                     pass
                else: 
                     automation_map = {
                        "watabou": "city",
                        "watabou_city": "city",
                        "watabou_region": "region",
                        "watabou_dungeon": "dungeon",
                        "mapgen4_wild": "wilderness"
                     }
                     if map_type in automation_map:
                         # New Generation (Dungeon, City, etc)
                         internal_type = automation_map[map_type]
                         print(f"🤖 [Main] Arquiteto solicitou NOVO mapa ({internal_type})...")
                         from .map_automation import MapAutomator
                         automator = MapAutomator()
                         data_url = await automator.generate_map(internal_type)
                         if data_url:
                             header, encoded = data_url.split(",", 1)
                             img_data = base64.b64decode(encoded)
                             filename = f"auto_{internal_type}_{uuid.uuid4().hex[:6]}.png"
                             filepath = os.path.join(MAPS_DIR, filename)
                             with open(filepath, "wb") as f:
                                 f.write(img_data)
                             
                             visual_url = f"http://localhost:8000/maps/{filename}"
                             visual_markdown_to_append = f"\n\n![Mapa Automático]({visual_url})"
                             
                             # Use NEW map bytes for DM
                             map_bytes_for_dm = img_data
                             print("⚡ [Main] Novo mapa gerado e enviado ao Mestre.")

    except Exception as e:
        print(f"Architect Error: {e}")

    # 4. Generate Response (Gemma 27b)
    # Combine Intro + Selected
    full_dm_context = f"{INTRO_CONTEXT}\n\n{selected_content}"
    
    try:
        # Pass character sheet summary if available
        char_sheet = getattr(session, 'character_sheet', "")
        
        t0 = time.time()
        chat_history = session.history
        
        # PASS IMAGE BYTES DIRECTLY TO DM
        response_text = llm_client.generate_dm_response(
            req.message, 
            full_dm_context, 
            character_sheet_content=char_sheet, 
            chat_history=chat_history,
            image_data=map_bytes_for_dm
        )
        t1 = time.time()
        print(f"⏱️ [27b] Tempo de Resposta do Mestre (c/ Visual): {t1 - t0:.2f}s")
        
        # We do NOT append visual markdown anymore. 
        # We will return the map_url in the JSON response.
        
    except Exception as e:
        print(f"LLM DM Error: {e}")
        return {"response": f"[Erro] {str(e)}", "selected_context_files": files if 'files' in locals() else []}
    
    # 5. Save/Return
    session.add_message("assistant", response_text)
    
    # 6. Combat Start Trigger (Heuristic or DM Tag)
    # If DM outputs [COMBAT_START] or user typed /combate (debug)
    if "[COMBAT_START]" in response_text or "/combate" in req.message.lower():
         if not session.combat_engine.active:
             print("⚔️ [Main] Iniciando mecânica de combate!")
             # Init dummy combat for prototype
             session.combat_engine.start_combat(
                 {
                     "name": "Dorn", "hp": 30, "ac": 16, "dex_mod": 1,
                     "attacks": [{"name": "Machado de Batalha", "bonus": 5, "damage": "1d8+3"}]
                 },
                 [
                     {"name": "Goblin 1", "hp": 7, "ac": 15, "dex_mod": 2, "attacks": [{"name": "Cimitarra", "bonus": 4, "damage": "1d6+2"}]}, 
                     {"name": "Goblin 2", "hp": 7, "ac": 15, "dex_mod": 2, "attacks": [{"name": "Arco Curto", "bonus": 4, "damage": "1d6+2"}]}
                 ]
             )
             response_text += "\n\n⚔️ **COMBATE INICIADO!**\n(Iniciativa Rolada! Digite 'atacar [alvo]', 'esquiva', ou 'correr'.)"
             # Update history with the announcement
             session.add_message("assistant", "\n\n⚔️ **COMBATE INICIADO!**")

    # Determine which Map URL to send (if any)
    # If visual_url was just generated (above in Architect block), use it.
    # OR if session has a cached region map, use that.
    
    final_map_url = None
    
    # Check if a new specific map was generated in this turn (from Architect block)
    if 'visual_url' in locals() and "http" in visual_url:
        final_map_url = visual_url
    # Fallback to cached region map if available and no specific map was generated
    elif session.cached_map_url:
        final_map_url = session.cached_map_url

    return {
        "response": response_text,
        "selected_context_files": files if 'files' in locals() else [],
        "map_url": final_map_url
    }

@app.post("/upload/character")
async def upload_character(session_id: str = Body(...), file: UploadFile = File(...)):
    # Save file
    session = state_manager.get_session(session_id)
    if not session:
        raise HTTPException(404, "Session not found")
        
    content = await file.read()
    # Process image with Vision Model
    try:
        sheet_summary = llm_client.analyze_character_sheet(content, file.content_type)
        session.character_sheet = sheet_summary
    except Exception as e:
        session.character_sheet = f"Erro ao processar imagem: {str(e)}"
    
    return {"status": "ok", "info": session.character_sheet}

if __name__ == "__main__":
    import uvicorn
    import asyncio
    import sys
    
    # Enforce ProactorEventLoop on Windows for Playwright compatibility
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        
    # Use reload=False to avoid Windows Subprocess/SelectorLoop issues
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=False)
