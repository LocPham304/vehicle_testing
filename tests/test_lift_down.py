"""Test riêng một lượt hạ tay. Mặc định mô phỏng."""

if __package__:
    from .test_lift_up import run_lift_check
else:
    from test_lift_up import run_lift_check


def main(argv=None):
    return run_lift_check("ha", argv)


if __name__ == "__main__":
    raise SystemExit(main())
