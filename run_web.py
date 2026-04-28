#!/usr/bin/env python3
"""
SchoolCamp web server entry point.

Usage:
    python run_web.py [--port PORT] [--no-scheduler]

Options:
    --port PORT         TCP port to listen on (default: 5000)
    --no-scheduler      Disable the background auto-scrape scheduler
"""
import argparse
import os
import sys

# Add project root to path so that 'scraper' and 'web' packages are importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    parser = argparse.ArgumentParser(
        description="SchoolCamp interactive web dashboard"
    )
    parser.add_argument(
        "--port", type=int, default=5000,
        help="TCP port to bind (default: 5000)"
    )
    parser.add_argument(
        "--no-scheduler", action="store_true",
        help="Do not start the background scrape scheduler"
    )
    args = parser.parse_args()

    # Ensure data directory exists
    os.makedirs(os.path.join(os.path.dirname(__file__), "data"), exist_ok=True)

    print("SchoolCamp Web Dashboard")
    print("=" * 40)
    print(f"  URL : http://localhost:{args.port}")
    print(f"  Background scheduler : {'disabled' if args.no_scheduler else 'enabled'}")
    print("  Press Ctrl+C to stop")
    print("=" * 40)

    from web.app import app, start_scheduler

    if not args.no_scheduler:
        start_scheduler()

    app.run(host="0.0.0.0", port=args.port, debug=False)


if __name__ == "__main__":
    main()
