"""Preview or test the four robot expressions on the TM1640 16x8 matrix."""

import argparse
import math
from pathlib import Path
import sys
import time

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from vehicle_testing.hardware.displays.link import DisplayLink


MATRIX_CLK = 7
MATRIX_DIO = 5

# Frames from the legacy robot driver, one byte per column (bit 0 at the top).
FACES = {
    "smile": (0x00, 0x00, 0x02, 0x07, 0x07, 0x42, 0x80, 0x80,
              0x80, 0x80, 0x42, 0x07, 0x07, 0x02, 0x00, 0x00),
    "cry": (0x00, 0x02, 0x02, 0x3E, 0x02, 0x42, 0x20, 0x20,
            0x20, 0x20, 0x42, 0x02, 0x3E, 0x02, 0x02, 0x00),
    "normal": (0x18, 0x24, 0x24, 0x24, 0x24, 0x24, 0x18, 0x00,
               0x00, 0x18, 0x24, 0x24, 0x24, 0x24, 0x24, 0x18),
    "excited": (0x00, 0x00, 0x02, 0x07, 0x07, 0x42, 0xA0, 0xA0,
                0xA0, 0xA0, 0x42, 0x07, 0x07, 0x02, 0x00, 0x00),
}


def run_faces(names, seconds, gpio):
    configured = []
    display = None
    try:
        gpio.setmode(gpio.BCM)
        for pin in (MATRIX_CLK, MATRIX_DIO):
            gpio.setup(pin, gpio.OUT, initial=gpio.HIGH)
            configured.append(pin)
        display = DisplayLink(gpio, MATRIX_CLK, MATRIX_DIO, ack=False)
        for name in names:
            print(f"Hien thi {name} trong {seconds:g} giay.", flush=True)
            display.show(FACES[name], brightness=2)
            time.sleep(seconds)
    finally:
        try:
            if display is not None:
                display.send([0x80])
        finally:
            if configured:
                gpio.cleanup(configured)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Test 4 bieu cam tren LED ma tran 16x8.")
    parser.add_argument("--face", choices=("all", *FACES), default="all")
    parser.add_argument("--seconds", type=float, default=3.0, help="So giay hien moi hinh.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Xem hinh trong terminal (mac dinh).")
    mode.add_argument("--run", action="store_true", help="Hien tren ma tran that.")
    args = parser.parse_args(argv)
    if not math.isfinite(args.seconds) or args.seconds <= 0:
        parser.error("--seconds phai la so huu han lon hon 0.")

    names = tuple(FACES) if args.face == "all" else (args.face,)
    if not args.run:
        for name in names:
            print(f"\n{name}:")
            for row in range(8):
                print("".join("#" if column & (1 << row) else "." for column in FACES[name]))
        return 0

    try:
        import RPi.GPIO as GPIO

        print(f"TM1640 | SCLK=BCM{MATRIX_CLK} | DIN=BCM{MATRIX_DIO}", flush=True)
        run_faces(names, args.seconds, GPIO)
    except KeyboardInterrupt:
        return 130
    except (ImportError, OSError, RuntimeError, ValueError) as error:
        print(f"Loi LED/GPIO: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
