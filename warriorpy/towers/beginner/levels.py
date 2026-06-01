from warriorpy.engine.level import _build_from_grid
from warriorpy.engine.units import Sludge, ThickSludge, Archer, Captive


def get_levels():
    levels = []

    # Level 1: First Steps — 1x9, warrior at 0, sludge at 7, stairs at 8
    levels.append(_build_from_grid(
        1,
        grid_lines=[" " * 9],
        warrior_pos=(0, 0),
        stairs_pos=(0, 8),
        units=[(Sludge(), (0, 7))],
        time_bonus=20,
    ))

    # Level 2: Rescue Mission — 1x8, captive at 3, sludge at 5, stairs at 7
    levels.append(_build_from_grid(
        2,
        grid_lines=[" " * 8],
        warrior_pos=(0, 0),
        stairs_pos=(0, 7),
        units=[(Captive(), (0, 3)), (Sludge(), (0, 5))],
        time_bonus=25,
    ))

    # Level 3: Archers — 1x9, archer at 4, sludge at 7, stairs at 8
    levels.append(_build_from_grid(
        3,
        grid_lines=[" " * 9],
        warrior_pos=(0, 0),
        stairs_pos=(0, 8),
        units=[(Archer(), (0, 4)), (Sludge(), (0, 7))],
        time_bonus=25,
    ))

    # Level 4: Surrounded — 3x9, warrior at (1,0), two sludge, captive, stairs
    levels.append(_build_from_grid(
        4,
        grid_lines=[" " * 9, " " * 9, " " * 9],
        warrior_pos=(1, 0),
        stairs_pos=(1, 8),
        units=[
            (Sludge(), (1, 4)),
            (Sludge(), (1, 6)),
            (Captive(), (0, 5)),
        ],
        time_bonus=30,
    ))

    # Level 5: Thick Enemies — 1x9, ThickSludge at 5, sludge at 7, stairs at 8
    levels.append(_build_from_grid(
        5,
        grid_lines=[" " * 9],
        warrior_pos=(0, 0),
        stairs_pos=(0, 8),
        units=[(ThickSludge(), (0, 5)), (Sludge(), (0, 7))],
        time_bonus=30,
    ))

    # Level 6: Two Archers — 3x9, two archers, two captives, stairs
    levels.append(_build_from_grid(
        6,
        grid_lines=[" " * 9, " " * 9, " " * 9],
        warrior_pos=(1, 0),
        stairs_pos=(1, 8),
        units=[
            (Archer(), (1, 3)),
            (Archer(), (1, 6)),
            (Captive(), (0, 4)),
            (Captive(), (2, 5)),
        ],
        time_bonus=35,
    ))

    # Level 7: Mixed Threats — 1x11: sludge blocks TS while warrior fights archer
    levels.append(_build_from_grid(
        7,
        grid_lines=[" " * 11],
        warrior_pos=(0, 0),
        stairs_pos=(0, 10),
        units=[
            (Sludge(), (0, 2)),
            (Captive(), (0, 4)),
            (Archer(), (0, 6)),
            (ThickSludge(), (0, 9)),
        ],
        time_bonus=40,
    ))

    # Level 8: The Gauntlet — 3x9
    levels.append(_build_from_grid(
        8,
        grid_lines=[" " * 9, " " * 9, " " * 9],
        warrior_pos=(1, 0),
        stairs_pos=(1, 8),
        units=[
            (Sludge(), (1, 2)),
            (Archer(), (0, 4)),
            (Archer(), (2, 4)),
            (ThickSludge(), (1, 6)),
            (Captive(), (0, 7)),
        ],
        time_bonus=45,
    ))

    # Level 9: Final Floor — 1x11
    levels.append(_build_from_grid(
        9,
        grid_lines=[" " * 11],
        warrior_pos=(0, 0),
        stairs_pos=(0, 10),
        units=[
            (ThickSludge(), (0, 3)),
            (Captive(), (0, 5)),
            (ThickSludge(), (0, 6)),
            (Archer(), (0, 8)),
            (ThickSludge(), (0, 9)),
        ],
        time_bonus=50,
    ))

    return levels
