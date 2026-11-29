
import sys
from pathlib import Path

from nexion.nexion import run


def main():
    if len(sys.argv) < 2:
        print("Usage: nexion <filename.nxn>")
        return

    filename = Path(sys.argv[1])

    try:
        source = filename.read_text(encoding="utf-8")
        run(source)
    except Exception as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
