import random
import re
from typing import List, Dict, Optional, Any, Tuple

class CombatParticipant:
    def __init__(self, name: str, is_player: bool, hp: int, ac: int, dex_mod: int, attacks: List[Dict]):
        self.name = name
        self.is_player = is_player
        self.max_hp = hp
        self.current_hp = hp
        self.ac = ac
        self.dex_mod = dex_mod
        self.attacks = attacks # [{"name": "Longsword", "bonus": 5, "damage": "1d8+3"}]
        
        # State
        self.initiative = 0
        self.conditions = [] # "prone", "dodging", "unconscious"
        self.death_saves = {"success": 0, "fail": 0}
        
    def is_alive(self):
        return self.current_hp > 0

class CombatEngine:
    def __init__(self):
        self.participants: List[CombatParticipant] = []
        self.current_turn_index: int = 0
        self.round: int = 1
        self.active: bool = False
        self.pending_manual_roll: Optional[Dict] = None # When we need user input for Dice parsing
        self.log_history: List[str] = []

    def log(self, text: str):
        self.log_history.append(text)
        return text

    def start_combat(self, player_data: Dict, enemies_data: List[Dict]):
        """
        player_data: {"name": "Dorn", "hp": 30, "ac": 16, "dex_mod": 1, "attacks": [...]}
        """
        self.participants = []
        
        # Player
        p = CombatParticipant(
            player_data.get("name", "Player"),
            True,
            player_data.get("hp", 30),
            player_data.get("ac", 15),
            player_data.get("dex_mod", 0),
            player_data.get("attacks", [{"name": "Ataque Básico", "bonus": 3, "damage": "1d6+1"}])
        )
        self.participants.append(p)
        
        # Enemies
        for e in enemies_data:
            npc = CombatParticipant(
                e.get("name", "Inimigo"),
                False,
                e.get("hp", 10),
                e.get("ac", 12),
                e.get("dex_mod", 1),
                e.get("attacks", [{"name": "Ataque", "bonus": 4, "damage": "1d6+2"}])
            )
            self.participants.append(npc)
            
        # 1. Initiative Check (Dex Check)
        roll_log = []
        for p in self.participants:
            roll = random.randint(1, 20)
            p.initiative = roll + p.dex_mod
            roll_log.append(f"{p.name}: {roll}+{p.dex_mod}=**{p.initiative}**")
            
        # Tie breaker: Dex Mod? For simplicity, random float sort key or just stable sort
        self.participants.sort(key=lambda x: x.initiative, reverse=True)
        
        self.current_turn_index = 0
        self.round = 1
        self.active = True
        self.pending_manual_roll = None
        
        self.log(f"⚔️ **Iniciativa Rolada!**\n" + " | ".join(roll_log))
        self.log(f"👉 Turno de **{self.get_current_actor().name}**.")

    def get_current_actor(self) -> CombatParticipant:
        return self.participants[self.current_turn_index]
        
    def _advance_index(self):
        """Advances index without triggering logic."""
        # Clear temp conditions
        actor = self.get_current_actor()
        if "dodging" in actor.conditions:
            actor.conditions.remove("dodging")
            
        self.current_turn_index = (self.current_turn_index + 1) % len(self.participants)
        if self.current_turn_index == 0:
            self.round += 1
            
    def next_turn(self):
        self._advance_index()
        self._check_and_process_npcs()
        
    def _check_and_process_npcs(self):
        """Checks if current actor is NPC. If so, runs loop until Player turn."""
        steps = 0
        while self.active and not self.get_current_actor().is_player and steps < 50:
             # Skip dead
             if not self.get_current_actor().is_alive():
                 self._advance_index()
                 steps += 1
                 continue
                 
             # Process Logic
             self._process_npc_logic(self.get_current_actor())
             self._advance_index()
             steps += 1
             
        # Loop finished. Either Player turn or Game Over or Limit
        if self.active and self.get_current_actor().is_player:
             # Check death saves immediately
             if self.get_current_actor().current_hp <= 0:
                 self.pending_manual_roll = {"type": "death_save", "actor": self.get_current_actor().name}
                 
    def handle_player_input(self, text: str) -> str:
        # 1. Check Pending
        # ... (same)
        # At end of any action that ends turn:
        # self.next_turn() (which triggers loop)
        actor = self.get_current_actor()
        
        # 1. Check Pending Manual Rolls
        if self.pending_manual_roll:
            if self.pending_manual_roll["type"] == "death_save":
                 val = self._extract_number(text)
                 if val is not None:
                     return self._resolve_death_save(actor, val)
                 else:
                     return f"💀 **Testes de Morte ({actor.death_saves['success']}/3 Sucessos, {actor.death_saves['fail']}/3 Falhas)**\nRole 1d20 para ver se sobrevive!"

            elif self.pending_manual_roll["type"] == "attack_roll":
                 val = self._extract_number(text)
                 if val is not None:
                      return self._resolve_attack(val)
                 return "Digite o resultado do ataque."
                 
            elif self.pending_manual_roll["type"] == "damage_roll":
                 val = self._extract_number(text)
                 if val is not None:
                      return self._resolve_damage(val)
                 return "Digite o resultado do dano."

        if not actor.is_player:
            # If we are here, something stalled. Force check.
            self._check_and_process_npcs()
            if not self.get_current_actor().is_player:
                 return f"⏳ Aguarde, processando turnos..."
            # If we fixed it, return prompt
            return self._get_player_prompt()

        if not actor.is_alive():
            return "💀 Você está inconsciente."

        text = text.lower()
        if "atacar" in text or "ataque" in text:
            target = self._find_target(text)
            if not target: return "Atacar quem?"
            attack = actor.attacks[0]
            self.pending_manual_roll = {"type": "attack_roll", "attacker": actor, "target": target, "attack_stat": attack}
            return f"⚔️ Você ataca {target.name}. Role **1d20 + {attack['bonus']}**."
            
        elif "esquiva" in text:
            actor.conditions.append("dodging")
            msg = "🛡️ Você usa Esquiva."
            self.next_turn()
            return msg + "\n" + self._get_history_since_last()

        elif "correr" in text:
            self.next_turn()
            return "🏃 Você usa Dash.\n" + self._get_history_since_last()
            
        return "Ação desconhecida (Atacar, Esquiva, Correr)."

    def _resolve_attack(self, roll_val: int) -> str:
        data = self.pending_manual_roll
        target = data["target"]
        attack_stat = data["attack_stat"]
        
        is_crit = (roll_val - attack_stat["bonus"]) == 20 # Approximation if user inputs total
        # Ideally user inputs NATURAL roll. But request said "result of dice".
        # Let's assume user inputs TOTAL. So check if Total - Bonus == 20? 
        # Actually without splitting, hard to know Nat 20. 
        # Prompt: "Role 1d20..." 
        # Checking Hit vs AC
        
        # Check Dodge (Disadvantage is complex for manual input "result", user handles disadv before saying result usually)
        # But we can simulate if we auto-rolled. Since human rolls, assume they applied disadv.
        
        if roll_val >= target.ac:
            self.pending_manual_roll = {"type": "damage_roll", "target": target, "dmg_str": attack_stat["damage"]}
            msg = f"✅ **ACERTOU!** ({roll_val} vs AC {target.ac}).\n🎲 Agora role o dano: **{attack_stat['damage']}**."
            if is_crit: 
                msg = f"🌟 **CRÍTICO!** ({roll_val}).\n🎲 Role o DOBRO dos dados de dano: **{attack_stat['damage']}**."
            return msg
        else:
            self.pending_manual_roll = None
            self.next_turn()
            return f"❌ **ERROU!** ({roll_val} vs AC {target.ac}). Seu ataque reflete na armadura ou erra o alvo.\n" + self._get_history_since_last() + self._get_player_prompt()

    def _resolve_damage(self, dmg_val: int) -> str:
        target = self.pending_manual_roll["target"]
        target.current_hp -= dmg_val
        
        status = f"💥 {target.name} toma {dmg_val} de dano."
        if target.current_hp <= 0:
            target.current_hp = 0
            status += f" 💀 **{target.name} CAIU!**"
            if not target.is_player:
                # NPC Death
                pass
                
        self.pending_manual_roll = None
        
        # Check Victory
        enemies_alive = [p for p in self.participants if not p.is_player and p.current_hp > 0]
        if not enemies_alive:
            self.active = False
            return status + "\n\n🏆 **VITÓRIA!** Todos os inimigos foram derrotados."
            
        self.next_turn()
        return status + "\n" + self._get_history_since_last() + self._get_player_prompt()

    def _resolve_death_save(self, actor, roll: int):
        success = roll >= 10
        crit_success = roll == 20
        crit_fail = roll == 1
        
        msg = f"🎲 Death Save: {roll} -> "
        
        if crit_success:
            actor.current_hp = 1
            actor.death_saves = {"success": 0, "fail": 0}
            msg += "**20 Natural!** Você recobra a consciência com 1 HP! Levante-se!"
            self.pending_manual_roll = None
            # Player turn continues? Usually ends turn or allows action?
            # 5e: Regains 1 HP immediately. Happens start of turn. So yes.
        elif success:
            actor.death_saves["success"] += 1
            msg += "Sucesso."
        elif crit_fail:
            actor.death_saves["fail"] += 2
            msg += "**Falha Crítica!** (2 marcas de falha)."
        else:
            actor.death_saves["fail"] += 1
            msg += "Falha."
            
        # Check Final State
        if actor.death_saves["success"] >= 3:
            actor.current_hp = 0 # Stable
            actor.death_saves = {"success": 0, "fail": 0} # Reset? Or Stable condition.
            msg += "\n✨ **Estabilizado!** Você não corre mais risco de morte (por enquanto)."
            self.next_turn()
        elif actor.death_saves["fail"] >= 3:
            msg += "\n💀 **MORTO.** Seu personagem pereceu."
            self.active = False # Or remove from party
            # Game Over logic
        else:
            if not crit_success:
                self.next_turn()
                
        return msg + "\n" + (self._get_history_since_last() + self._get_player_prompt() if self.active else "")

    def _process_npc_logic(self, npc: CombatParticipant):
        # AI Logic
        target = next((p for p in self.participants if p.is_player and p.current_hp > 0), None)
        if target:
            attack = npc.attacks[0]
            to_hit = random.randint(1, 20) + attack["bonus"]
            if "dodging" in target.conditions:
                to_hit = min(to_hit, random.randint(1, 20) + attack["bonus"])
                
            if to_hit >= target.ac:
                dmg = self._roll_dice_string(attack["damage"])
                target.current_hp -= dmg
                self.log(f"👹 {npc.name} ataca {target.name}: {to_hit} (ACERTOU!). 💥 {dmg} dano.")
            else:
                self.log(f"👹 {npc.name} ataca {target.name}: {to_hit} (Errou).")
        else:
            self.log(f"👹 {npc.name} não vê alvos vivos.")
            
    def _get_history_since_last(self):
        # Return recent logs to show what happened
        # For simplicity, just show last 5 logs or clear log buffer?
        # A buffer is better.
        out = "\n".join(self.log_history[-5:]) # Last 5 events
        return out

    def _get_player_prompt(self):
        act = self.get_current_actor()
        if not self.active: return ""
        if act.is_player and act.current_hp <= 0:
             self.pending_manual_roll = {"type": "death_save", "actor": act.name}
             return f"💀 **Sua vez!** Você está com 0 HP. Role um Death Save (d20)."
        return f"\n👉 **Sua vez!** HP: {act.current_hp}/{act.max_hp}. (Atacar, Esquiva, Correr)"


    def _extract_number(self, text: str) -> Optional[int]:
        nums = re.findall(r'\d+', text)
        if nums: return int(nums[0])
        return None
        
    def _find_target(self, text: str) -> Optional[CombatParticipant]:
        # Simple string match
        for p in self.participants:
            if not p.is_player and p.name.lower() in text:
                return p
        # Fallback: Is there only one enemy?
        enemies = [p for p in self.participants if not p.is_player and p.is_alive()]
        if len(enemies) == 1:
            return enemies[0]
        return None

    def _roll_dice_string(self, dice: str) -> int:
        # e.g. "1d6+2"
        try:
            parts = dice.split('+')
            modifier = int(parts[1]) if len(parts) > 1 else 0
            d_part = parts[0]
            num, d_val = map(int, d_part.split('d'))
            total = sum(random.randint(1, d_val) for _ in range(num)) + modifier
            return total
        except:
            return 4 # Check fail fallback
