import uuid
from typing import Dict, List, Any
from .combat_engine import CombatEngine

class Session:
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.history: List[Dict[str, str]] = [] # [{"role": "user", "content": "..."}]
        self.character_sheet: str = None # Path or content
        self.adventure: str = None # Path or content
        
        # Pre-generated Map Cache
        self.cached_map_url: str = None
        self.cached_map_description: str = None
        self.map_status: str = "pending" # pending, generating, ready, failed
        self.extra_data: Dict = {}
        
        # Combat
        self.combat_engine = CombatEngine()
        
    def add_message(self, role: str, content: str):
        self.history.append({"role": role, "content": content})

class StateManager:
    def __init__(self):
        self.sessions: Dict[str, Session] = {}
        
    def create_session(self) -> str:
        s_id = str(uuid.uuid4())
        self.sessions[s_id] = Session(s_id)
        return s_id
        
    def get_session(self, session_id: str) -> Session:
        return self.sessions.get(session_id)
