"""Run the adapted MIT upstream hook after explicit user authorization."""
import argparse
import runpy
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
UPSTREAM_HOOK = BASE / 'tools' / 'upstream' / 'auto_attach_hook.py'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--approved', action='store_true')
    parser.add_argument('--seconds', type=int, default=120)
    args = parser.parse_args()
    if not args.approved:
        parser.error('首次采集必须已获得用户明确许可。')
    if args.seconds <= 0:
        parser.error('--seconds 必须大于 0。')
    sys.argv = [str(UPSTREAM_HOOK), str(args.seconds)]
    runpy.run_path(str(UPSTREAM_HOOK), run_name='__main__')


if __name__ == '__main__':
    main()
