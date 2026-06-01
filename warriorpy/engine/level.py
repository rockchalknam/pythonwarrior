from warriorpy.engine.units import (
    Warrior, Enemy, Captive, Archer, DIRECTION_DELTAS, _resolve_direction, ABSOLUTE_DIRS
)
from warriorpy.engine.floor import Floor


class Level:
    def __init__(self, number, floor, warrior, time_bonus=0):
        self.number = number
        self.floor = floor
        self.warrior = warrior
        self.time_bonus = time_bonus
        self.turn = 0
        self.max_turns = 100
        self.log = []

    def run(self, play_turn, quiet=False):
        warrior = self.warrior
        floor = self.floor

        while self.turn < self.max_turns:
            self.turn += 1
            if not quiet:
                print(f"\n--- Turn {self.turn} ---")
                print(floor.render())
                print(f"HP: {warrior.hp}/{warrior.max_hp}  Score: {warrior.score}")

            # player turn
            warrior._clear_action()
            play_turn(warrior)

            result = self._execute_warrior_action(warrior)
            if not quiet:
                if result:
                    print(f"  Warrior: {result}")

            if self._check_win():
                score = warrior.score + max(0, self.time_bonus - self.turn)
                return True, score

            if not warrior.is_alive():
                return False, warrior.score

            # enemy turns
            self._enemy_turns(quiet)

            if not warrior.is_alive():
                return False, warrior.score

            if self._check_win():
                score = warrior.score + max(0, self.time_bonus - self.turn)
                return True, score

        return False, warrior.score

    def _execute_warrior_action(self, warrior):
        action = warrior._action
        args = warrior._action_args

        if action is None:
            return "did nothing"

        if action == "walk":
            return self._do_walk(warrior, args or "forward")
        elif action == "attack":
            return self._do_attack(warrior, args or "forward")
        elif action == "shoot":
            return self._do_shoot(warrior, args or "forward")
        elif action == "rest":
            return self._do_rest(warrior)
        elif action == "rescue":
            return self._do_rescue(warrior, args or "forward")
        elif action == "pivot":
            return self._do_pivot(warrior, args or "backward")
        return f"unknown action {action}"

    def _do_walk(self, warrior, direction):
        abs_dir = _resolve_direction(direction, warrior.facing)
        dr, dc = DIRECTION_DELTAS[abs_dir]
        r, c = warrior.position
        nr, nc = r + dr, c + dc
        sp = self.floor.get_space(nr, nc)
        if sp.is_wall():
            return "walked into a wall"
        if sp.is_empty() or sp.is_stairs():
            self.floor.move_unit(warrior, nr, nc)
            return f"walked {direction}"
        return f"blocked, cannot walk {direction}"

    def _do_attack(self, warrior, direction):
        sp = self.floor.get_space_in_direction(warrior.position, warrior.facing, direction)
        unit = sp.get_unit()
        if unit is not None and isinstance(unit, Enemy):
            unit.take_damage(warrior.atk)
            msg = f"attacked {type(unit).__name__} for {warrior.atk} dmg (hp={unit.hp})"
            if not unit.is_alive():
                self.floor.remove_unit(unit)
                warrior.score += 10
                msg += " — DEFEATED"
            return msg
        elif unit is not None and isinstance(unit, Captive):
            return "attacked captive (friendly fire!)"
        return f"attacked air {direction}"

    def _do_shoot(self, warrior, direction):
        spaces = self.floor.look_in_direction(warrior.position, warrior.facing, direction)
        for sp in spaces[:warrior.shoot_range]:
            unit = sp.get_unit()
            if unit is not None and isinstance(unit, Enemy):
                unit.take_damage(3)
                msg = f"shot {type(unit).__name__} for 3 dmg (hp={unit.hp})"
                if not unit.is_alive():
                    self.floor.remove_unit(unit)
                    warrior.score += 10
                    msg += " — DEFEATED"
                return msg
        return "shot into empty space"

    def _do_rest(self, warrior):
        recover = max(1, round(warrior.max_hp * 0.25))
        old = warrior.hp
        warrior.hp = min(warrior.max_hp, warrior.hp + recover)
        return f"rested, recovered {warrior.hp - old} HP"

    def _do_rescue(self, warrior, direction):
        sp = self.floor.get_space_in_direction(warrior.position, warrior.facing, direction)
        unit = sp.get_unit()
        if unit is not None and isinstance(unit, Captive):
            self.floor.remove_unit(unit)
            warrior.score += 20
            return "rescued captive! +20 pts"
        return f"no captive to rescue {direction}"

    def _do_pivot(self, warrior, direction):
        abs_dir = _resolve_direction(direction, warrior.facing)
        warrior.facing = abs_dir
        return f"pivoted to face {abs_dir}"

    def _enemy_turns(self, quiet):
        warrior = self.warrior
        floor = self.floor
        enemies = [u for u in floor.all_units() if isinstance(u, Enemy)]
        for enemy in enemies:
            if not enemy.is_alive():
                continue
            if isinstance(enemy, Archer):
                self._archer_turn(enemy, warrior, quiet)
            else:
                self._melee_turn(enemy, warrior, quiet)

    def _melee_turn(self, enemy, warrior, quiet):
        # try attack adjacent
        for abs_dir in ABSOLUTE_DIRS:
            dr, dc = DIRECTION_DELTAS[abs_dir]
            r, c = enemy.position
            sp = self.floor.get_space(r + dr, c + dc)
            if sp.is_warrior():
                warrior.take_damage(enemy.atk)
                if not quiet:
                    print(f"  {type(enemy).__name__} attacks warrior for {enemy.atk} (hp={warrior.hp})")
                return
        # move toward warrior
        self._move_toward(enemy, warrior)

    def _archer_turn(self, archer, warrior, quiet):
        # shoot if in range
        for abs_dir in ABSOLUTE_DIRS:
            dr, dc = DIRECTION_DELTAS[abs_dir]
            r, c = archer.position
            for dist in range(1, archer.range + 1):
                nr, nc = r + dr * dist, c + dc * dist
                sp = self.floor.get_space(nr, nc)
                if sp.is_warrior():
                    warrior.take_damage(archer.atk)
                    if not quiet:
                        print(f"  Archer shoots warrior for {archer.atk} (hp={warrior.hp})")
                    return
                if not sp.is_empty() and not sp.is_stairs():
                    break

    def _move_toward(self, enemy, warrior):
        er, ec = enemy.position
        wr, wc = warrior.position
        dr = 0 if wr == er else (1 if wr > er else -1)
        dc = 0 if wc == ec else (1 if wc > ec else -1)
        # prefer row movement
        if dr != 0:
            sp = self.floor.get_space(er + dr, ec)
            if sp.is_empty():
                self.floor.move_unit(enemy, er + dr, ec)
                return
        if dc != 0:
            sp = self.floor.get_space(er, ec + dc)
            if sp.is_empty():
                self.floor.move_unit(enemy, er, ec + dc)

    def _check_win(self):
        warrior = self.warrior
        floor = self.floor
        if floor._stairs is None:
            return False
        return warrior.position == floor._stairs


def _build_from_grid(number, grid_lines, warrior_pos, warrior_facing="east",
                     stairs_pos=None, units=None, time_bonus=20):
    rows = len(grid_lines)
    cols = max(len(l) for l in grid_lines) if grid_lines else 0
    floor = Floor(rows, cols)

    if stairs_pos:
        floor.set_stairs(*stairs_pos)

    warrior = Warrior()
    warrior.facing = warrior_facing
    warrior._floor = floor
    floor.place(warrior, *warrior_pos)

    if units:
        for unit, pos in units:
            floor.place(unit, *pos)

    return Level(number, floor, warrior, time_bonus=time_bonus)
