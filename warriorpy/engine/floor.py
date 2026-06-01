from warriorpy.engine.space import Space
from warriorpy.engine.units import DIRECTION_DELTAS, ABSOLUTE_DIRS, _resolve_direction


class Floor:
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
        self._grid = [[Space() for _ in range(cols)] for _ in range(rows)]
        self._stairs = None  # (row, col)

    def place(self, unit, row, col):
        self._grid[row][col].set_unit(unit)
        unit.position = (row, col)

    def set_stairs(self, row, col):
        self._stairs = (row, col)
        self._grid[row][col] = Space(terrain="stairs")

    def get_space(self, row, col):
        if row < 0 or row >= self.rows or col < 0 or col >= self.cols:
            return Space(terrain="wall")
        return self._grid[row][col]

    def get_space_in_direction(self, pos, facing, direction):
        abs_dir = _resolve_direction(direction, facing)
        dr, dc = DIRECTION_DELTAS[abs_dir]
        r, c = pos[0] + dr, pos[1] + dc
        return self.get_space(r, c)

    def look_in_direction(self, pos, facing, direction):
        abs_dir = _resolve_direction(direction, facing)
        dr, dc = DIRECTION_DELTAS[abs_dir]
        spaces = []
        r, c = pos[0] + dr, pos[1] + dc
        while 0 <= r < self.rows and 0 <= c < self.cols:
            spaces.append(self._grid[r][c])
            r += dr
            c += dc
        if not spaces:
            spaces.append(Space(terrain="wall"))
        return spaces

    def listen(self, warrior):
        units = []
        for r in range(self.rows):
            for c in range(self.cols):
                sp = self._grid[r][c]
                u = sp.get_unit()
                if u is not None and u is not warrior:
                    units.append(sp)
        return units

    def direction_of_stairs(self, pos, facing):
        if self._stairs is None:
            return "forward"
        sr, sc = self._stairs
        pr, pc = pos
        dr = sr - pr
        dc = sc - pc
        # pick dominant axis
        if abs(dr) >= abs(dc):
            abs_dir = "south" if dr > 0 else "north"
        else:
            abs_dir = "east" if dc > 0 else "west"
        # convert to relative
        facing_idx = ABSOLUTE_DIRS.index(facing)
        abs_idx = ABSOLUTE_DIRS.index(abs_dir)
        rel_idx = (abs_idx - facing_idx) % 4
        from warriorpy.engine.units import RELATIVE_DIRS
        return RELATIVE_DIRS[rel_idx]

    def move_unit(self, unit, new_row, new_col):
        old_r, old_c = unit.position
        self._grid[old_r][old_c].set_unit(None)
        self._grid[new_row][new_col].set_unit(unit)
        unit.position = (new_row, new_col)

    def remove_unit(self, unit):
        r, c = unit.position
        self._grid[r][c].set_unit(None)
        unit.position = None

    def render(self):
        lines = []
        for r in range(self.rows):
            row_str = "|"
            for c in range(self.cols):
                sp = self._grid[r][c]
                row_str += repr(sp)
            row_str += "|"
            lines.append(row_str)
        return "\n".join(lines)

    def all_units(self):
        units = []
        for r in range(self.rows):
            for c in range(self.cols):
                u = self._grid[r][c].get_unit()
                if u is not None:
                    units.append(u)
        return units
