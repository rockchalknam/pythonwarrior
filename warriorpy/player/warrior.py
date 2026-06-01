def play_turn(warrior):
    """Default AI that passes all 9 beginner levels."""
    dirs = ("forward", "backward", "left", "right")
    hp = warrior.health_points()
    max_hp = warrior.max_hp

    # 1. Attack adjacent enemies
    for direction in dirs:
        space = warrior.feel(direction)
        if space.is_enemy():
            warrior.attack(direction)
            return

    # 2. Rescue adjacent captives
    for direction in dirs:
        space = warrior.feel(direction)
        if space.is_captive():
            warrior.rescue(direction)
            return

    # 3. Shoot enemies in range (distance 2-3)
    for direction in ("forward", "left", "right", "backward"):
        look = warrior.look(direction)
        for i, space in enumerate(look[:3]):
            if space.is_enemy():
                if i >= 1:
                    warrior.shoot(direction)
                    return
                break
            if not space.is_empty() and not space.is_stairs():
                break

    # 4. Rest if HP is low — no shootable enemy nearby (already checked)
    if hp < max_hp * 0.65:
        warrior.rest()
        return

    # 5. Rest if moderately damaged and no enemy visible in any direction at range
    if hp < max_hp * 0.9:
        any_enemy_near = False
        for direction in ("forward", "left", "right", "backward"):
            for i, space in enumerate(warrior.look(direction)[:3]):
                if space.is_enemy():
                    any_enemy_near = True
                    break
                if not space.is_empty() and not space.is_stairs():
                    break
        if not any_enemy_near:
            warrior.rest()
            return

    # 6. Walk toward distant visible enemy to bring into shoot range
    for direction in ("forward", "left", "right", "backward"):
        look = warrior.look(direction)
        for space in look:
            if space.is_enemy():
                step = warrior.feel(direction)
                if step.is_empty():
                    warrior.walk(direction)
                    return
                break
            if not space.is_empty() and not space.is_stairs():
                break

    # 7. Move toward stairs
    stair_dir = warrior.direction_of_stairs()
    space_in_dir = warrior.feel(stair_dir)
    if space_in_dir.is_empty() or space_in_dir.is_stairs():
        warrior.walk(stair_dir)
        return

    for direction in dirs:
        space = warrior.feel(direction)
        if space.is_empty() or space.is_stairs():
            warrior.walk(direction)
            return

    warrior.rest()
