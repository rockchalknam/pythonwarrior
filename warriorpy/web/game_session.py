"""In-memory game session — one level at a time."""
import types
import traceback
from warriorpy.towers.beginner.levels import get_levels
from warriorpy.engine.units import Enemy, Captive, Archer


DEFAULT_AI = open(__import__("pathlib").Path(__file__).parent.parent / "player" / "warrior.py").read()

UNIT_LABELS = {
    "Warrior": ("@", "warrior"),
    "Sludge": ("s", "sludge"),
    "ThickSludge": ("S", "thick-sludge"),
    "Archer": ("a", "archer"),
    "Captive": ("C", "captive"),
}


class GameSession:
    def __init__(self):
        self.reset()

    def reset(self, level_num: int = 1, ai_code: str = DEFAULT_AI):
        self.level_num = level_num
        self.ai_code = ai_code
        self.levels = get_levels()
        self.level = next((l for l in self.levels if l.number == level_num), self.levels[0])
        self.done = False
        self.success = False
        self.log: list[str] = []
        self.scores: dict[int, int] = {}
        self.error: str | None = None
        self._compile_ai(ai_code)

    def _compile_ai(self, code: str):
        try:
            mod = types.ModuleType("player_ai")
            exec(compile(code, "<player>", "exec"), mod.__dict__)
            self.play_turn = mod.play_turn
            self.error = None
        except Exception as e:
            self.play_turn = None
            self.error = f"Syntax error: {e}"

    def step(self) -> dict:
        """Advance one turn. Returns the current render state."""
        if self.done or self.play_turn is None:
            return self._state()

        level = self.level
        warrior = level.warrior
        floor = level.floor

        level.turn += 1
        turn_log = [f"Turn {level.turn}"]

        # player turn
        warrior._clear_action()
        try:
            self.play_turn(warrior)
        except Exception as e:
            self.error = f"AI error on turn {level.turn}: {traceback.format_exc(limit=3)}"
            self.done = True
            return self._state()

        result = level._execute_warrior_action(warrior)
        if result:
            turn_log.append(f"  ⚔ {result}")

        if level._check_win():
            score = warrior.score + max(0, level.time_bonus - level.turn)
            self.scores[level.number] = score
            self.done = True
            self.success = True
            turn_log.append(f"  ✅ Level complete! Score: {score}")
            self.log.extend(turn_log)
            return self._state()

        if not warrior.is_alive():
            self.done = True
            self.success = False
            turn_log.append("  💀 Warrior died!")
            self.log.extend(turn_log)
            return self._state()

        # enemy turns
        enemies = [u for u in floor.all_units() if isinstance(u, Enemy)]
        for enemy in enemies:
            if not enemy.is_alive():
                continue
            if isinstance(enemy, Archer):
                old_hp = warrior.hp
                level._archer_turn(enemy, warrior, quiet=True)
                if warrior.hp < old_hp:
                    turn_log.append(f"  🏹 Archer shoots for {old_hp - warrior.hp} dmg (HP={warrior.hp})")
            else:
                old_hp = warrior.hp
                level._melee_turn(enemy, warrior, quiet=True)
                if warrior.hp < old_hp:
                    turn_log.append(f"  👊 {type(enemy).__name__} hits for {old_hp - warrior.hp} dmg (HP={warrior.hp})")

        if not warrior.is_alive():
            self.done = True
            self.success = False
            turn_log.append("  💀 Warrior died!")

        if level._check_win():
            score = warrior.score + max(0, level.time_bonus - level.turn)
            self.scores[level.number] = score
            self.done = True
            self.success = True
            turn_log.append(f"  ✅ Level complete! Score: {score}")

        if level.turn >= level.max_turns:
            self.done = True
            self.success = False
            turn_log.append("  ⏱ Time limit reached!")

        self.log.extend(turn_log)
        return self._state()

    def _state(self) -> dict:
        level = self.level
        warrior = level.warrior
        floor = level.floor
        grid = []
        for r in range(floor.rows):
            row = []
            for c in range(floor.cols):
                sp = floor._grid[r][c]
                u = sp.get_unit()
                if u is not None:
                    cls = type(u).__name__
                    sym, css = UNIT_LABELS.get(cls, ("?", "unknown"))
                    row.append({"type": css, "symbol": sym, "hp": getattr(u, "hp", None),
                                "max_hp": getattr(u, "max_hp", None)})
                elif sp.is_stairs():
                    row.append({"type": "stairs", "symbol": "▶", "hp": None, "max_hp": None})
                elif sp.is_wall():
                    row.append({"type": "wall", "symbol": "█", "hp": None, "max_hp": None})
                else:
                    row.append({"type": "empty", "symbol": "", "hp": None, "max_hp": None})
            grid.append(row)

        return {
            "level_num": level.number,
            "turn": level.turn,
            "hp": warrior.hp,
            "max_hp": warrior.max_hp,
            "score": warrior.score,
            "facing": warrior.facing,
            "done": self.done,
            "success": self.success,
            "grid": grid,
            "log": self.log[-20:],
            "error": self.error,
            "scores": self.scores,
            "total_score": sum(self.scores.values()),
        }
