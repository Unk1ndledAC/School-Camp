#!/usr/bin/env python3
"""
SchoolCamp - Graduate school summer/winter camp and guaranteed postgraduate admission notice scraper.

Usage examples:
    python run_scraper.py                         # scrape all schools, export Excel
    python run_scraper.py --schools pku tsinghua  # specific schools only
    python run_scraper.py --type summer           # summer camps only
    python run_scraper.py --export-only           # re-export existing data
    python run_scraper.py --output out.xlsx       # custom output filename
    python run_scraper.py --list-schools          # list supported schools
    python run_scraper.py --date-start 2025-01-01 --date-end 2025-12-31

Date Range:
    By default, the scraper fetches ALL matching notices regardless of date.
    Use --date-start and --date-end to filter notices by publish date.
    Format: YYYY-MM-DD (e.g., 2025-01-01)
    Example: --date-start 2025-01-01  # Only notices from 2025 onwards
"""
import argparse
import logging
import os
import sys
from datetime import datetime

# ---- optional colour support ----
try:
    import colorama
    colorama.init(autoreset=True)
    GRN  = colorama.Fore.GREEN
    YLW  = colorama.Fore.YELLOW
    RED  = colorama.Fore.RED
    CYN  = colorama.Fore.CYAN
    BOLD = colorama.Style.BRIGHT
    RST  = colorama.Style.RESET_ALL
except ImportError:
    GRN = YLW = RED = CYN = BOLD = RST = ""


def setup_logging(verbose: bool = False):
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler("scraper.log", encoding="utf-8"),
        ],
    )


def print_banner():
    print(f"""
{CYN}{BOLD}
+----------------------------------------------------------+
|  SchoolCamp - University Camp / Guaranteed Admission    |
|     Covers major 211/985 universities in China          |
+----------------------------------------------------------+
{RST}""")


def list_schools():
    from scraper.models import SCHOOL_REGISTRY
    print(f"\n{BOLD}Supported schools:{RST}")
    print(f"{'Code':<14} {'Name':<45} {'985':<6} {'211'}")
    print("-" * 72)
    for code, info in SCHOOL_REGISTRY.items():
        t985 = f"{GRN}yes{RST}" if info.get("is_985") else "   "
        t211 = f"{GRN}yes{RST}" if info.get("is_211") else "   "
        print(f"{code:<14} {info['name']:<45} {t985:<6} {t211}")
    print(f"\nTotal: {len(SCHOOL_REGISTRY)} schools")


def print_summary(notices, elapsed: float):
    type_count: dict = {}
    school_count: dict = {}
    for n in notices:
        type_count[n.type_label] = type_count.get(n.type_label, 0) + 1
        school_count[n.school_name] = school_count.get(n.school_name, 0) + 1

    print(f"\n{CYN}{BOLD}--- Scrape Summary ---{RST}")
    print(f"  Total notices : {BOLD}{len(notices)}{RST}")
    print(f"  Elapsed       : {elapsed:.1f}s")
    print(f"  By type:")
    for t, cnt in sorted(type_count.items(), key=lambda x: -x[1]):
        print(f"    {t}: {cnt}")
    print(f"  Top schools (up to 10):")
    for school, cnt in sorted(school_count.items(), key=lambda x: -x[1])[:10]:
        print(f"    {school}: {cnt}")


def main():
    parser = argparse.ArgumentParser(
        description="SchoolCamp - university camp/guaranteed admission scraper",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--schools", nargs="+", metavar="CODE",
        help="School codes to scrape (space-separated); default: all",
    )
    parser.add_argument(
        "--type", choices=["all", "summer", "winter", "exempt"],
        default="all", dest="notice_type",
        help="Filter by notice type (default: all)",
    )
    parser.add_argument(
        "--export-only", action="store_true",
        help="Skip scraping, only re-export existing data",
    )
    parser.add_argument(
        "--output", metavar="FILE",
        help="Excel output file path (auto-named if omitted)",
    )
    parser.add_argument(
        "--sort-by",
        choices=["publish_date", "deadline", "crawl_time", "school_name"],
        default="publish_date",
        help="Sort field for Excel output (default: publish_date)",
    )
    parser.add_argument(
        "--workers", type=int, default=3,
        help="Concurrent scraping threads (default: 3)",
    )
    parser.add_argument(
        "--no-excel", action="store_true",
        help="Do not write Excel file (JSON only)",
    )
    parser.add_argument(
        "--list-schools", action="store_true",
        help="List all supported schools and exit",
    )
    parser.add_argument(
        "--verbose", "-v", action="store_true",
        help="Enable verbose logging",
    )
    parser.add_argument(
        "--date-start",
        help="Filter notices published on or after this date (YYYY-MM-DD). "
             "Default: no start date filter (scrape all historical notices)",
    )
    parser.add_argument(
        "--date-end",
        help="Filter notices published on or before this date (YYYY-MM-DD). "
             "Default: no end date filter",
    )

    args = parser.parse_args()
    setup_logging(args.verbose)
    print_banner()

    if args.list_schools:
        list_schools()
        return

    from scraper.scheduler import run_full_pipeline, load_existing_data
    from scraper.exporter import export_to_excel
    from scraper.models import SCHOOL_REGISTRY

    start = datetime.now()

    if args.export_only:
        print(f"{YLW}Export-only mode: loading existing data...{RST}")
        notices = load_existing_data()
        print(f"  Loaded {len(notices)} notices.")
    else:
        schools = args.schools
        if schools:
            invalid = [s for s in schools if s not in SCHOOL_REGISTRY]
            if invalid:
                print(f"{RED}Unknown school codes: {', '.join(invalid)}{RST}")
                print("Run with --list-schools to see valid codes.")
                sys.exit(1)
            print(f"{CYN}Scraping {len(schools)} school(s): {', '.join(schools)}{RST}")
        else:
            print(f"{CYN}Scraping all {len(SCHOOL_REGISTRY)} registered schools...{RST}")

        print(f"  Type filter : {args.notice_type}")
        print(f"  Workers     : {args.workers}")
        if args.date_start or args.date_end:
            print(f"  Date range  : {args.date_start or '(no start)'} to {args.date_end or '(no end)'}")
        else:
            print(f"  Date range  : ALL (no filter - scrapes all historical notices)")
        print()

        notices = run_full_pipeline(
            school_codes=schools,
            notice_type=args.notice_type,
            max_workers=args.workers,
            verbose=True,
            date_start=args.date_start,
            date_end=args.date_end,
        )

    elapsed = (datetime.now() - start).total_seconds()
    print_summary(notices, elapsed)

    if not args.no_excel and notices:
        path = export_to_excel(notices, args.output, sort_by=args.sort_by)
        print(f"\n{GRN}Excel saved: {path}{RST}")

    print(f"\n{GRN}Done.{RST}")


if __name__ == "__main__":
    main()
