import asyncio
import base64
import json
import os
import sys
import time
import uuid
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from fastapi import BackgroundTasks, Body, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .llm_client import LLMClient
from .paths import (
    get_contexts_dir,
    get_env_path,
    get_frontend_dist_dir,
    get_maps_dir,
)
from .state_manager import StateManager

# CRITICAL: Enforce ProactorEventLoop on Windows for Playwright + Uvicorn
if sys.platform == "win32":
    try:
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    except Exception:
        pass

env_path = get_env_path()
if env_path.exists():
    load_dotenv(dotenv_path=env_path, override=False)

app = FastAPI(title="DM3 - Mestre de D&D 5e")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAPS_DIR = str(get_maps_dir())
app.mount("/maps", StaticFiles(directory=MAPS_DIR), name="maps")

state_manager = StateManager()
llm_client = LLMClient()

# Load Intro Context if available
CONTEXT_DIR = get_contexts_dir()
INTRO_FILE = CONTEXT_DIR / "main_intro.txt"
try:
    INTRO_CONTEXT = INTRO_FILE.read_text(encoding="utf-8")
except FileNotFoundError:
    INTRO_CONTEXT = ""

CONTEXT_ITEMS_METADATA = []
if CONTEXT_DIR.exists():
    CONTEXT_ITEMS_METADATA = sorted(
        f.name for f in CONTEXT_DIR.iterdir() if f.is_file() and f.name.startswith("item_")
    )


class ChatRequest(BaseModel):
    session_id: str
    message: str


class MoveRequest(BaseModel):
    session_id: str
    x: int
    y: int


@app.get("/health")
async def health():
    return {"status": "ok"}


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
        data_url = await asyncio.wait_for(automator.generate_map("region"), timeout=45.0)

        if data_url:
            _, encoded = data_url.split(",", 1)
            img_data = base64.b64decode(encoded)
            filename = f"auto_region_{uuid.uuid4().hex[:6]}.png"
            filepath = os.path.join(MAPS_DIR, filename)

            with open(filepath, "wb") as f:
                f.write(img_data)

            visual_url = f"/maps/{filename}"
            session.cached_map_url = visual_url
            session.extra_data = getattr(session, "extra_data", {})
            session.extra_data["map_path"] = filepath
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
    background_tasks.add_task(background_map_generation, s_id)
    return {"session_id": s_id}


@app.post("/chat")
async def chat(req: ChatRequest, background_tasks: BackgroundTasks):
    session = state_manager.get_session(req.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    session.add_message("user", req.message)

    # --- COMBAT CHECK ---
    if session.combat_engine.active:
        combat_res = session.combat_engine.handle_player_input(req.message)
        if combat_res != "UNKNOWN_ACTION":
            session.add_message("assistant", combat_res)
            return {
                "response": combat_res,
                "selected_context_files": [],
                "map_url": session.cached_map_url,
                "arena": session.combat_engine.get_arena_state(),
            }

    # --- ARCHITECT & MAP HANDLING ---
    map_bytes_for_dm: Optional[bytes] = None
    new_visual_url: Optional[str] = None

    if hasattr(session, "extra_data") and "map_path" in session.extra_data:
        map_path = session.extra_data["map_path"]
        if os.path.exists(map_path):
            try:
                with open(map_path, "rb") as img_f:
                    map_bytes_for_dm = img_f.read()
                print("⚡ [Main] Imagem do mapa carregada para envio ao Mestre (Multimodal).")
            except Exception as e:
                print(f"Error loading cached map: {e}")

    # --- CONTEXT SELECTION (BIBLIOTECARIO) & ARCHITECT CONCURRENTLY ---
    selected_files, architect_output = await asyncio.gather(
        asyncio.to_thread(
            llm_client.select_context, req.message, INTRO_CONTEXT, CONTEXT_ITEMS_METADATA
        ),
        asyncio.to_thread(llm_client.generate_map_json, req.message),
    )

    selected_content = ""
    MAX_CHARS = 45000
    current_chars = len(INTRO_CONTEXT)
    for filename in selected_files:
        if current_chars >= MAX_CHARS:
            break
        file_path = CONTEXT_DIR / filename
        if file_path.is_file():
            try:
                content = file_path.read_text(encoding="utf-8")
                if current_chars + len(content) <= MAX_CHARS:
                    selected_content += f"--- {filename} ---\n{content}\n\n"
                    current_chars += len(content)
            except Exception as e:
                print(f"Erro ao ler contexto {filename}: {e}")

    print(f"📚 [Bibliotecário] Arquivos selecionados: {selected_files}")

    try:
        if architect_output and "NO_VISUAL" not in architect_output and "{" in architect_output:
            data = json.loads(architect_output)
            map_type = data.get("type", "")

            if map_type == "watabou_region" and map_bytes_for_dm:
                pass
            else:
                automation_map = {
                    "watabou": "city",
                    "watabou_city": "city",
                    "watabou_region": "region",
                    "watabou_dungeon": "dungeon",
                    "mapgen4_wild": "wilderness",
                }
                if map_type in automation_map:
                    internal_type = automation_map[map_type]
                    print(f"🤖 [Main] Arquiteto solicitou NOVO mapa ({internal_type})...")
                    from .map_automation import MapAutomator

                    automator = MapAutomator()
                    data_url = await asyncio.wait_for(
                        automator.generate_map(internal_type), timeout=45.0
                    )
                    if data_url:
                        _, encoded = data_url.split(",", 1)
                        img_data = base64.b64decode(encoded)
                        filename = f"auto_{internal_type}_{uuid.uuid4().hex[:6]}.png"
                        filepath = os.path.join(MAPS_DIR, filename)

                        with open(filepath, "wb") as f:
                            f.write(img_data)

                        new_visual_url = f"/maps/{filename}"
                        session.cached_map_url = new_visual_url
                        session.extra_data["map_path"] = filepath
                        map_bytes_for_dm = img_data
                        print("⚡ [Main] Novo mapa gerado e enviado ao Mestre.")
    except Exception as e:
        print(f"Architect Error: {e}")

    # --- GENERATE DM RESPONSE ---
    full_dm_context = f"{INTRO_CONTEXT}\n\n{selected_content}".strip()
    try:
        char_sheet = getattr(session, "character_sheet", "") or ""
        t0 = time.time()
        response_text = await asyncio.to_thread(
            llm_client.generate_dm_response,
            req.message,
            full_dm_context,
            char_sheet,
            list(session.history),
            map_bytes_for_dm,
        )
        t1 = time.time()
        print(f"⏱️ [DM] Tempo de Resposta do Mestre: {t1 - t0:.2f}s")
    except Exception as e:
        print(f"LLM DM Error: {e}")
        return {"response": f"[Erro] {str(e)}", "selected_context_files": selected_files}

    session.add_message("assistant", response_text)

    # --- COMBAT START TRIGGER ---
    if "[COMBAT_START]" in response_text or "/combate" in req.message.lower():
        if not session.combat_engine.active:
            print("⚔️ [Main] Iniciando mecânica de combate!")
            char_sheet = getattr(session, "character_sheet", "") or ""
            setup = await asyncio.to_thread(
                llm_client.extract_combat_setup, response_text, char_sheet
            )

            if setup and setup.get("player") and setup.get("enemies"):
                player_data = setup["player"]
                enemies_data = setup["enemies"]
            else:
                player_data = {
                    "name": "Dorn",
                    "hp": 30,
                    "ac": 16,
                    "dex_mod": 1,
                    "attacks": [{"name": "Machado de Batalha", "bonus": 5, "damage": "1d8+3"}],
                }
                enemies_data = [
                    {
                        "name": "Goblin 1",
                        "hp": 7,
                        "ac": 15,
                        "dex_mod": 2,
                        "attacks": [{"name": "Cimitarra", "bonus": 4, "damage": "1d6+2"}],
                    },
                    {
                        "name": "Goblin 2",
                        "hp": 7,
                        "ac": 15,
                        "dex_mod": 2,
                        "attacks": [{"name": "Arco Curto", "bonus": 4, "damage": "1d6+2"}],
                    },
                ]

            terrain_theme = (setup or {}).get("terrain_theme", "dungeon")
            session.combat_engine.start_combat(player_data, enemies_data)
            session.combat_engine.setup_arena(
                terrain_theme=terrain_theme,
                background_url=new_visual_url or session.cached_map_url,
            )
            combat_banner = (
                "\n\n⚔️ **COMBATE INICIADO!**\n"
                "(Iniciativa Rolada! Digite 'atacar [alvo]', 'esquiva', ou 'correr'.)"
            )
            response_text += combat_banner
            session.add_message("assistant", "\n\n⚔️ **COMBATE INICIADO!**")

    final_map_url = new_visual_url or session.cached_map_url
    arena_state = (
        session.combat_engine.get_arena_state()
        if (session.combat_engine.active or session.combat_engine.participants)
        else None
    )

    return {
        "response": response_text,
        "selected_context_files": selected_files,
        "map_url": final_map_url,
        "arena": arena_state,
    }


@app.post("/combat/move")
async def combat_move(req: MoveRequest):
    session = state_manager.get_session(req.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    ok, msg = session.combat_engine.move_player(req.x, req.y)
    return {
        "ok": ok,
        "message": msg,
        "arena": session.combat_engine.get_arena_state(),
    }


@app.post("/upload/character")
async def upload_character(session_id: str = Body(...), file: UploadFile = File(...)):
    session = state_manager.get_session(session_id)
    if not session:
        raise HTTPException(404, "Session not found")

    content = await file.read()
    try:
        sheet_summary = llm_client.analyze_character_sheet(
            content, file.content_type or "image/png"
        )
        session.character_sheet = sheet_summary
    except Exception as e:
        session.character_sheet = f"Erro ao processar ficha: {str(e)}"

    return {"status": "ok", "info": session.character_sheet}


# --- UNIFIED FRONTEND SERVING (PRODUCTION / DESKTOP .EXE) ---
FRONTEND_DIST = get_frontend_dist_dir()
if FRONTEND_DIST.exists():
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        candidate = (FRONTEND_DIST / full_path).resolve()
        if (
            full_path
            and candidate.is_file()
            and str(candidate).startswith(str(FRONTEND_DIST.resolve()))
        ):
            return FileResponse(candidate)
        return FileResponse(FRONTEND_DIST / "index.html")


if __name__ == "__main__":
    import uvicorn

    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=False)
