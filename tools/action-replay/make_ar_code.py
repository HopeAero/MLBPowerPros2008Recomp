"""Generate a raw Action Replay write for a known Wii MEM1 address."""
import argparse


def number(text):
    return int(text, 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("width", type=int, choices=(8, 16, 32), help="write width in bits")
    parser.add_argument("address", type=number, help="Wii guest address, e.g. 0x81039819")
    parser.add_argument("value", type=number, help="decimal or 0x-prefixed value")
    args = parser.parse_args()
    width = args.width // 8
    if not 0x80000000 < args.address <= 0x81800000 - width or args.address % width:
        parser.error("address must be aligned for the selected width and inside Wii MEM1")
    if not 0 <= args.value < 1 << args.width:
        parser.error("value must fit the selected width")

    size = {8: 0, 16: 1, 32: 2}[args.width]
    command = (size << 25) | (args.address - 0x80000000)
    print(f"{command:08X} {args.value:08X}")


if __name__ == "__main__":
    main()
