"""
Export module: write scraped notices to Excel or JSON, with sorting support.
"""
import json
import logging
import os
from datetime import datetime
from typing import List, Optional

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from .models import CampNotice

logger = logging.getLogger(__name__)

_DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def sort_notices(
    notices: List[CampNotice],
    by: str = "publish_date",
    reverse: bool = True,
) -> List[CampNotice]:
    """
    Sort notices.

    :param by:      field name: publish_date | deadline | crawl_time | school_name
    :param reverse: True = descending (newest first)
    """
    def key(n: CampNotice):
        v = getattr(n, by, None)
        return str(v) if v else "0000-00-00"

    return sorted(notices, key=key, reverse=reverse)


def export_to_excel(
    notices: List[CampNotice],
    output_path: Optional[str] = None,
    sort_by: str = "publish_date",
) -> str:
    """
    Export notices to a formatted Excel workbook.

    :param notices:     list of CampNotice objects
    :param output_path: target file path; auto-generated if None
    :param sort_by:     sorting field
    :return:            absolute path to the written file
    """
    if output_path is None:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = os.path.join(_DATA_DIR, f"results_{ts}.xlsx")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    notices = sort_notices(notices, by=sort_by)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Camp_Notices"

    # --- Styles ---
    hdr_font  = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
    hdr_fill  = PatternFill(start_color="2E5F8A", end_color="2E5F8A", fill_type="solid")
    hdr_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell_align = Alignment(vertical="center", wrap_text=True)
    thin = Side(style="thin", color="CCCCCC")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    TYPE_COLORS = {
        "summer": "FFE4B5",
        "winter": "B0E0E6",
        "exempt": "90EE90",
        "baoyan": "90EE90",  # backward compatibility
        "other":  "F5F5F5",
    }

    # --- Headers ---
    COLUMNS = [
        ("School",          16),
        ("Tier",            10),
        ("Department",      20),
        ("Title",           45),
        ("Type",            14),
        ("Published",       14),
        ("Deadline",        14),
        ("URL",             40),
        ("Summary",         50),
        ("Crawled At",      18),
    ]
    for col_idx, (header, width) in enumerate(COLUMNS, 1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font  = hdr_font
        cell.fill  = hdr_fill
        cell.alignment = hdr_align
        cell.border = border
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    ws.row_dimensions[1].height = 28
    ws.freeze_panes = "A2"

    # --- Data rows ---
    for row_idx, n in enumerate(notices, 2):
        row_fill = PatternFill(
            start_color=TYPE_COLORS.get(n.notice_type, "FFFFFF"),
            end_color=TYPE_COLORS.get(n.notice_type, "FFFFFF"),
            fill_type="solid",
        )
        row_data = [
            n.school_name,
            n.school_tags,
            n.department,
            n.title,
            n.type_label,
            n.publish_date or "",
            n.deadline or "",
            n.url,
            n.summary,
            n.crawl_time,
        ]
        for col_idx, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.alignment = cell_align
            cell.border = border
            cell.fill = row_fill
            if col_idx == 8 and isinstance(value, str) and value.startswith("http"):
                cell.font = Font(color="0070C0", underline="single")
                cell.hyperlink = value
        ws.row_dimensions[row_idx].height = 32

    # --- Legend sheet ---
    ws_leg = wb.create_sheet("Legend")
    legend = [
        ["Color",       "Type",           "Description"],
        ["Orange",      "Summer Camp",    "Summer school / camp recruitment"],
        ["Light Blue",  "Winter Camp",    "Winter school / camp"],
        ["Light Green", "Guaranteed Admission", "Guaranteed postgraduate admission (exemption)"],
        ["Light Gray",  "Other",          "Other related notices"],
    ]
    for r, row in enumerate(legend, 1):
        for c, val in enumerate(row, 1):
            cell = ws_leg.cell(row=r, column=c, value=val)
            cell.border = border
            if r == 1:
                cell.font = Font(bold=True)
            if r > 1 and c == 1:
                colors = ["FFE4B5", "B0E0E6", "90EE90", "F5F5F5"]
                cell.fill = PatternFill(
                    start_color=colors[r - 2],
                    end_color=colors[r - 2],
                    fill_type="solid",
                )

    wb.save(output_path)
    logger.info("Excel exported: %s (%d rows)", output_path, len(notices))
    return output_path


def export_to_json(notices: List[CampNotice], output_path: str):
    """Export notices to a JSON file."""
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump([n.to_dict() for n in notices], f, ensure_ascii=False, indent=2)
    logger.info("JSON exported: %s", output_path)
