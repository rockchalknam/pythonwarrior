class Space:
    def __init__(self, unit=None, terrain="floor"):
        self._unit = unit
        self._terrain = terrain  # "floor", "wall", "stairs"

    def is_empty(self):
        return self._unit is None and self._terrain == "floor"

    def is_wall(self):
        return self._terrain == "wall"

    def is_stairs(self):
        return self._terrain == "stairs"

    def is_enemy(self):
        from warriorpy.engine.units import Enemy
        return self._unit is not None and isinstance(self._unit, Enemy)

    def is_captive(self):
        from warriorpy.engine.units import Captive
        return self._unit is not None and isinstance(self._unit, Captive)

    def is_warrior(self):
        from warriorpy.engine.units import Warrior
        return self._unit is not None and isinstance(self._unit, Warrior)

    def get_unit(self):
        return self._unit

    def set_unit(self, unit):
        self._unit = unit

    def __repr__(self):
        if self.is_wall():
            return "|"
        if self.is_stairs():
            return ">"
        if self._unit is not None:
            return repr(self._unit)
        return " "
