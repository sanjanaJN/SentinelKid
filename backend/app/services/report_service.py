"""Generate downloadable PDF safety reports from database records using ReportLab."""
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from io import BytesIO
from typing import Optional

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.orm import Session

from app.models import Child, Detection, Parent, SafetyAlert, ScreenTime, VideoActivity
from app.services.risk_engine import AGE_GROUP_PROFILES


def build_safety_report_pdf(
    db: Session,
    parent: Parent,
    child_id: Optional[str] = None,
) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="SentinelKid Safety Report",
    )

    styles = getSampleStyleSheet()
    navy_dark = colors.HexColor("#0A0D16")
    maroon_dark = colors.HexColor("#4A1626")
    slate_border = colors.HexColor("#CBD5E1")
    row_alt = colors.HexColor("#F8FAFC")

    title_style = ParagraphStyle(
        "SKTitle",
        parent=styles["Heading1"],
        fontSize=20,
        textColor=navy_dark,
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "SKSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#475569"),
        spaceAfter=14,
    )
    section_style = ParagraphStyle(
        "SKSection",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=maroon_dark,
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "SKBody",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#1E293B"),
    )

    children_q = db.query(Child).filter(Child.parent_id == parent.id, Child.is_active.is_(True))
    if child_id:
        children_q = children_q.filter(Child.id == child_id)
    children = children_q.all()
    child_ids = [c.id for c in children]
    scope_label = children[0].name if len(children) == 1 else f"All Children ({len(children)})"

    videos = (
        db.query(VideoActivity)
        .filter(VideoActivity.child_id.in_(child_ids))
        .order_by(VideoActivity.started_at.desc())
        .all()
        if child_ids
        else []
    )
    detections = (
        db.query(Detection)
        .filter(Detection.child_id.in_(child_ids))
        .order_by(Detection.created_at.desc())
        .all()
        if child_ids
        else []
    )
    alerts = (
        db.query(SafetyAlert)
        .filter(SafetyAlert.parent_id == parent.id, SafetyAlert.child_id.in_(child_ids))
        .order_by(SafetyAlert.created_at.desc())
        .all()
        if child_ids
        else []
    )

    today = date.today()
    week_ago = today - timedelta(days=6)
    screen_rows = (
        db.query(ScreenTime)
        .filter(ScreenTime.child_id.in_(child_ids), ScreenTime.date >= week_ago)
        .all()
        if child_ids
        else []
    )

    today_minutes = sum(r.minutes_watched for r in screen_rows if r.date == today)
    weekly_minutes = sum(r.minutes_watched for r in screen_rows)
    sim_count = sum(1 for a in alerts if a.is_simulated)
    real_alerts = [a for a in alerts if not a.is_simulated]

    elements = []
    elements.append(Paragraph("SentinelKid Family Safety Report", title_style))
    elements.append(
        Paragraph(
            f"Parent: {parent.full_name} ({parent.email}) | Scope: {scope_label} | Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
            subtitle_style,
        )
    )

    # 1. Activity & Detection Summary
    elements.append(Paragraph("1. Child Activity & Detection Summary", section_style))
    blocked_count = sum(1 for v in videos if v.action_taken == "blocked")
    released_count = sum(1 for v in videos if v.is_released)
    summary_data = [
        ["Metric", "Value"],
        ["Total Videos Monitored", str(len(videos))],
        ["Total Detections Logged", str(len(detections))],
        ["Total Safety Alerts (Real / Simulation)", f"{len(real_alerts)} real / {sim_count} simulation"],
        ["Videos Blocked / Released", f"{blocked_count} blocked / {released_count} released"],
        ["Screen Time Today", f"{today_minutes} minutes"],
        ["Screen Time (Last 7 Days)", f"{weekly_minutes} minutes"],
    ]
    t1 = Table(summary_data, colWidths=[95 * mm, 75 * mm])
    t1.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), navy_dark),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, row_alt]),
                ("GRID", (0, 0), (-1, -1), 0.5, slate_border),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(t1)

    # 2. Severity Distribution & Risk Categories
    elements.append(Paragraph("2. Severity Distribution & Risk Categories", section_style))
    sev_counts = defaultdict(int)
    cat_counts = defaultdict(int)
    for a in alerts:
        sev_counts[a.severity] += 1
        cat_counts[a.category] += 1

    sev_rows = [["Severity Level", "Count"]] + [
        [sev, str(sev_counts[sev])] for sev in ["LOW", "HIGH", "CRITICAL", "EXTREME"]
    ]
    t2 = Table(sev_rows, colWidths=[95 * mm, 75 * mm])
    t2.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), maroon_dark),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, row_alt]),
                ("GRID", (0, 0), (-1, -1), 0.5, slate_border),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(t2)
    elements.append(Spacer(1, 6))

    if cat_counts:
        cat_rows = [["Category", "Count"]] + [
            [cat.replace("_", " ").title(), str(cnt)]
            for cat, cnt in sorted(cat_counts.items(), key=lambda x: x[1], reverse=True)
        ]
        t3 = Table(cat_rows, colWidths=[95 * mm, 75 * mm])
        t3.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), navy_dark),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, row_alt]),
                    ("GRID", (0, 0), (-1, -1), 0.5, slate_border),
                    ("PADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        elements.append(t3)
    else:
        elements.append(Paragraph("No risk categories have been triggered in the selected period.", body_style))

    # 3. Screen-Time & Recent Incidents
    elements.append(Paragraph("3. Recent Flagged Incidents", section_style))
    if alerts:
        inc_rows = [["Video Title", "Category", "Severity", "Mode"]]
        for a in alerts[:10]:
            inc_rows.append(
                [
                    (a.video_title[:42] + "...") if len(a.video_title) > 45 else a.video_title,
                    a.category.replace("_", " ").title(),
                    a.severity,
                    "SIMULATION" if a.is_simulated else "AI Detection",
                ]
            )
        t4 = Table(inc_rows, colWidths=[72 * mm, 42 * mm, 26 * mm, 30 * mm])
        t4.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), navy_dark),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, row_alt]),
                    ("GRID", (0, 0), (-1, -1), 0.5, slate_border),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        elements.append(t4)
    else:
        elements.append(Paragraph("No safety incidents recorded yet.", body_style))

    # 4. Recommendations for Parents
    elements.append(Paragraph("4. Recommendations for Parents", section_style))
    recs = []
    for c in children:
        prof = AGE_GROUP_PROFILES.get(c.age_group, {})
        recs.append(f"- <b>{c.name} ({prof.get('label', c.age_group)}):</b> {prof.get('guidance', 'Maintain age-appropriate filtering.')}")
    if len(real_alerts) > 0:
        recs.append("- Review flagged clips together calmly and log false-positive feedback to support offline evaluation.")
    if today_minutes >= 90:
        recs.append("- Daily screen time is above 90 minutes; encourage screen breaks and verify daily limits in Parental Controls.")
    if not recs:
        recs.append("- Keep Chrome extension paired and review weekly analytics together.")

    for line in recs:
        elements.append(Paragraph(line, body_style))
        elements.append(Spacer(1, 3))

    doc.build(elements)
    return buffer.getvalue()
