#!/usr/bin/env python3
import sys

def main():
    if "--version" in sys.argv[1:]:
        from portadesk.app_constants import APP_NAME, APP_VERSION
        print(f"{APP_NAME} {APP_VERSION}")
        return 0
    from portadesk.app import run
    return run(sys.argv[1:])

if __name__ == "__main__":
    raise SystemExit(main())
