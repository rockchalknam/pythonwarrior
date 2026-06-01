import argparse
import sys


def main():
    parser = argparse.ArgumentParser(description="WarriorPy — a Python clone of WarriorJS")
    parser.add_argument("--level", type=int, default=None, help="Run only this level number (1-9)")
    parser.add_argument("--quiet", action="store_true", help="Suppress turn-by-turn output")
    args = parser.parse_args()

    from warriorpy.towers.beginner.levels import get_levels
    from warriorpy.player.warrior import play_turn

    levels = get_levels()

    if args.level is not None:
        levels = [l for l in levels if l.number == args.level]
        if not levels:
            print(f"No level {args.level} found.")
            sys.exit(1)

    total_score = 0
    all_passed = True

    for level in levels:
        if not args.quiet:
            print(f"\n{'='*40}")
            print(f"Level {level.number}")
            print(f"{'='*40}")

        success, score = level.run(play_turn, quiet=args.quiet)
        total_score += score

        status = "SUCCESS" if success else "FAILED"
        print(f"Level {level.number}: {status}  (score: {score})")

        if not success:
            all_passed = False

    print(f"\nTotal score: {total_score}")
    if all_passed:
        print("All levels passed!")
    else:
        print("Some levels failed.")
        sys.exit(1)


if __name__ == "__main__":
    main()
