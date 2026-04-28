"""
Flask web backend: REST API + APScheduler auto-refresh.
"""
import json
import logging
import os
import sys
import threading
from datetime import datetime
from typing import List

from flask import Flask, jsonify, render_template, request, send_file

try:
    from flask_cors import CORS
    _CORS_AVAILABLE = True
except ImportError:
    _CORS_AVAILABLE = False

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from scraper import (
    CampNotice,
    SCHOOL_REGISTRY,
    load_existing_data,
    run_full_pipeline,
    export_to_excel,
)
from scraper.exporter import sort_notices

logger = logging.getLogger(__name__)

app = Flask(__name__, template_folder="templates", static_folder="static")
if _CORS_AVAILABLE:
    CORS(app)

# ---------------------------------------------------------------------------
# Global scrape state
# ---------------------------------------------------------------------------
_scrape_lock = threading.Lock()
_scrape_status = {
    "running": False,
    "last_run": None,
    "last_count": 0,
    "progress": "idle",
    "error": None,
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _notice_to_dict(n: CampNotice) -> dict:
    return {
        "school_name":  n.school_name,
        "school_code":  n.school_code,
        "school_tags":  n.school_tags,
        "department":   n.department,
        "title":        n.title,
        "notice_type":  n.notice_type,
        "type_label":   n.type_label,
        "publish_date": n.publish_date or "",
        "deadline":     n.deadline or "",
        "url":          n.url,
        "summary":      n.summary,
        "crawl_time":   n.crawl_time,
        "is_985":       n.is_985,
        "is_211":       n.is_211,
    }


def _apply_filters(notices: List[CampNotice], args: dict) -> List[CampNotice]:
    keyword     = args.get("keyword", "").strip().lower()
    ntype       = args.get("type", "all")
    school      = args.get("school", "")
    is985       = args.get("is985", "")
    is211       = args.get("is211", "")
    date_from   = args.get("date_from", "")
    date_to     = args.get("date_to", "")
    sort_by     = args.get("sort_by", "publish_date")
    order       = args.get("order", "desc")

    result = notices

    if keyword:
        result = [
            n for n in result
            if keyword in n.title.lower()
            or keyword in n.school_name.lower()
            or keyword in n.department.lower()
            or keyword in n.summary.lower()
        ]
    if ntype != "all":
        result = [n for n in result if n.notice_type == ntype]
    if school:
        result = [n for n in result if n.school_code == school or school in n.school_name]
    if is985 == "1":
        result = [n for n in result if n.is_985]
    if is211 == "1":
        result = [n for n in result if n.is_211]
    if date_from:
        result = [n for n in result if (n.publish_date or "0000") >= date_from]
    if date_to:
        result = [n for n in result if (n.publish_date or "9999") <= date_to]

    return sort_notices(result, by=sort_by, reverse=(order == "desc"))


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/notices")
def api_notices():
    notices  = load_existing_data()
    filtered = _apply_filters(notices, request.args)

    page     = max(1, int(request.args.get("page", 1)))
    per_page = min(100, max(10, int(request.args.get("per_page", 20))))
    total    = len(filtered)
    start    = (page - 1) * per_page

    return jsonify({
        "total":    total,
        "page":     page,
        "per_page": per_page,
        "pages":    max(1, (total + per_page - 1) // per_page),
        "data":     [_notice_to_dict(n) for n in filtered[start: start + per_page]],
    })


@app.route("/api/schools")
def api_schools():
    return jsonify([
        {
            "code":   code,
            "name":   info["name"],
            "is_985": info.get("is_985", False),
            "is_211": info.get("is_211", False),
        }
        for code, info in SCHOOL_REGISTRY.items()
    ])


@app.route("/api/stats")
def api_stats():
    notices = load_existing_data()
    type_count: dict   = {}
    school_count: dict = {}
    monthly: dict      = {}

    for n in notices:
        type_count[n.type_label] = type_count.get(n.type_label, 0) + 1
        school_count[n.school_name] = school_count.get(n.school_name, 0) + 1
        if n.publish_date and len(n.publish_date) >= 7:
            ym = n.publish_date[:7]
            monthly[ym] = monthly.get(ym, 0) + 1

    return jsonify({
        "total":       len(notices),
        "by_type":     type_count,
        "top_schools": sorted(school_count.items(), key=lambda x: -x[1])[:15],
        "by_month":    sorted(monthly.items()),
        "last_update": _scrape_status.get("last_run"),
    })


@app.route("/api/scrape", methods=["POST"])
def api_scrape():
    if _scrape_status["running"]:
        return jsonify({"error": "A scrape job is already running."}), 409

    data   = request.get_json() or {}
    schools = data.get("schools")
    ntype   = data.get("type", "all")

    def _run():
        with _scrape_lock:
            _scrape_status.update(running=True, error=None, progress="Scraping...")
            try:
                results = run_full_pipeline(
                    school_codes=schools,
                    notice_type=ntype,
                    max_workers=3,
                    verbose=True,
                )
                _scrape_status.update(
                    last_count=len(results),
                    last_run=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    progress=f"Done: {len(results)} notices",
                )
            except Exception as e:
                _scrape_status.update(error=str(e), progress="Failed")
                logger.error("Scrape error: %s", e)
            finally:
                _scrape_status["running"] = False

    threading.Thread(target=_run, daemon=True).start()
    return jsonify({"message": "Scrape job started.", "status": _scrape_status})


@app.route("/api/scrape/status")
def api_scrape_status():
    return jsonify(_scrape_status)


@app.route("/api/export/excel")
def api_export_excel():
    notices  = load_existing_data()
    filtered = _apply_filters(notices, request.args)
    sort_by  = request.args.get("sort_by", "publish_date")

    ts       = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), "data", f"export_{ts}.xlsx"
    )
    export_to_excel(filtered, out_path, sort_by=sort_by)

    return send_file(
        out_path,
        as_attachment=True,
        download_name=f"SchoolCamp_{ts}.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


# ---------------------------------------------------------------------------
# APScheduler auto-refresh
# ---------------------------------------------------------------------------

def start_scheduler():
    try:
        from apscheduler.schedulers.background import BackgroundScheduler

        def scheduled_scrape():
            if not _scrape_status["running"]:
                logger.info("Scheduled scrape starting...")
                results = run_full_pipeline(max_workers=3, verbose=False)
                _scrape_status.update(
                    last_count=len(results),
                    last_run=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                )
                logger.info("Scheduled scrape done: %d notices", len(results))

        scheduler = BackgroundScheduler()
        scheduler.add_job(scheduled_scrape, "cron", hour=8,  minute=0)
        scheduler.add_job(scheduled_scrape, "cron", hour=18, minute=0)
        scheduler.start()
        logger.info("Scheduler started (runs at 08:00 and 18:00 daily)")
        return scheduler
    except ImportError:
        logger.warning("APScheduler not installed; auto-refresh disabled.")
        return None


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    os.makedirs(
        os.path.join(os.path.dirname(os.path.dirname(__file__)), "data"),
        exist_ok=True,
    )
    start_scheduler()
    print("\nSchoolCamp web server running at http://localhost:5000\nPress Ctrl+C to quit.\n")
    app.run(host="0.0.0.0", port=5000, debug=False)
