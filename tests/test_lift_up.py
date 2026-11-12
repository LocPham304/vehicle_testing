"""Test riêng một lượt nâng tay. Mặc định mô phỏng."""

import argparse
import sys

if __package__:
    from .test_lift_angle import MAX_ANGLE, MIN_ANGLE, LiftExperiment, number_in_range
else:
    from test_lift_angle import MAX_ANGLE, MIN_ANGLE, LiftExperiment, number_in_range


def run_lift_check(direction, argv=None):
    raising = direction == "nang"
    default_start, default_target = (MIN_ANGLE, MAX_ANGLE) if raising else (MAX_ANGLE, MIN_ANGLE)
    parser = argparse.ArgumentParser(description=f"Test rieng mot luot {direction} tay tren BCM 18.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Mo phong (mac dinh).")
    mode.add_argument("--run", action="store_true", help="Phat PWM that tren BCM 18.")
    parser.add_argument("--start-angle", type=float, help="Goc hien tai cua tay theo thang 0-90.")
    parser.add_argument("--target-angle", type=float, help="Goc dich theo thang 0-90.")
    parser.add_argument("--seconds", type=float, default=2.0, help="Thoi gian lenh, mac dinh 2 giay.")
    args = parser.parse_args(argv)

    if args.run and (args.start_angle is None or args.target_angle is None):
        parser.error("Chay that can --start-angle va --target-angle khop voi vi tri muon thu.")

    try:
        start = number_in_range(
            default_start if args.start_angle is None else args.start_angle,
            MIN_ANGLE, MAX_ANGLE, "Goc bat dau",
        )
        target = number_in_range(
            default_target if args.target_angle is None else args.target_angle,
            MIN_ANGLE, MAX_ANGLE, "Goc dich",
        )
        seconds = number_in_range(args.seconds, 0.2, 60, "Thoi gian (giay)")
    except ValueError as error:
        parser.error(str(error))

    if raising and target <= start:
        parser.error("Luot nang can goc dich lon hon goc bat dau.")
    if not raising and target >= start:
        parser.error("Luot ha can goc dich nho hon goc bat dau.")

    lift = LiftExperiment(start_angle=start, dry_run=not args.run)
    mode_label = "PWM THAT" if args.run else "MO PHONG"
    print(f"{mode_label} | {direction.upper()} | {start:g} -> {target:g} do trong {seconds:g} giay")
    result = 0
    try:
        lift.move(target, seconds)
    except KeyboardInterrupt:
        print("\nDa nhan Ctrl+C.", file=sys.stderr)
        result = 130
    except Exception as error:
        print(f"Loi khi {direction} tay: {error}", file=sys.stderr)
        result = 1
    finally:
        try:
            lift.release()
        except Exception as error:
            print(f"Loi khi tat PWM: {error}", file=sys.stderr)
            result = 1
    return result


def main(argv=None):
    return run_lift_check("nang", argv)


if __name__ == "__main__":
    raise SystemExit(main())
