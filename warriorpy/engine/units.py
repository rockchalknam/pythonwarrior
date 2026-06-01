ABSOLUTE_DIRS = ["north", "east", "south", "west"]
RELATIVE_DIRS = ["forward", "right", "backward", "left"]

# Absolute direction deltas: north=(-1,0), east=(0,1), south=(1,0), west=(0,-1)
DIRECTION_DELTAS = {
    "north": (-1, 0),
    "east": (0, 1),
    "south": (1, 0),
    "west": (0, -1),
}


def _resolve_direction(direction, facing):
    """Convert relative or absolute direction to absolute."""
    if direction in ABSOLUTE_DIRS:
        return direction
    if direction not in RELATIVE_DIRS:
        raise ValueError(f"Unknown direction: {direction}")
    facing_idx = ABSOLUTE_DIRS.index(facing)
    rel_idx = RELATIVE_DIRS.index(direction)
    return ABSOLUTE_DIRS[(facing_idx + rel_idx) % 4]


class Unit:
    symbol = "?"

    def __init__(self, hp, atk):
        self.max_hp = hp
        self.hp = hp
        self.atk = atk
        self.position = None  # (row, col)

    def is_alive(self):
        return self.hp > 0

    def take_damage(self, dmg):
        self.hp = max(0, self.hp - dmg)

    def __repr__(self):
        return self.symbol


class Enemy(Unit):
    pass


class Sludge(Enemy):
    symbol = "s"

    def __init__(self):
        super().__init__(hp=12, atk=3)


class ThickSludge(Enemy):
    symbol = "S"

    def __init__(self):
        super().__init__(hp=24, atk=4)


class Archer(Enemy):
    symbol = "a"

    def __init__(self):
        super().__init__(hp=6, atk=3)
        self.range = 3


class Captive(Unit):
    symbol = "C"

    def __init__(self):
        super().__init__(hp=1, atk=0)


class Warrior(Unit):
    symbol = "@"

    def __init__(self, hp=20):
        super().__init__(hp=hp, atk=5)
        self.facing = "east"
        self._floor = None
        self._action = None
        self._action_args = None
        self.score = 0
        self.shoot_range = 3

    # --- actions (one per turn) ---

    def walk(self, direction="forward"):
        self._set_action("walk", direction)

    def attack(self, direction="forward"):
        self._set_action("attack", direction)

    def shoot(self, direction="forward"):
        self._set_action("shoot", direction)

    def rest(self):
        self._set_action("rest", None)

    def rescue(self, direction="forward"):
        self._set_action("rescue", direction)

    def pivot(self, direction="backward"):
        self._set_action("pivot", direction)

    # --- senses ---

    def feel(self, direction="forward"):
        return self._floor.get_space_in_direction(self.position, self.facing, direction)

    def look(self, direction="forward"):
        return self._floor.look_in_direction(self.position, self.facing, direction)

    def listen(self):
        return self._floor.listen(self)

    def health_points(self):
        return self.hp

    def direction_of_stairs(self):
        return self._floor.direction_of_stairs(self.position, self.facing)

    # --- internals ---

    def _set_action(self, action, args):
        self._action = action
        self._action_args = args

    def _clear_action(self):
        self._action = None
        self._action_args = None
