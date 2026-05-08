# 用户分类 API | v1 jiajing(jiajing@163.com)

import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import UserSegment, SegmentDefinition, Transaction, RfmScore

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/overview")
def get_overview(db: Session = Depends(get_db)):
    total_users = db.query(func.count(UserSegment.id)).scalar() or 0
    total_revenue = db.query(func.coalesce(func.sum(Transaction.amount), 0)).scalar() or 0

    type_rows = db.query(UserSegment.segment_type, func.count(UserSegment.id)).group_by(UserSegment.segment_type).all()
    revenue_by_user = (
        db.query(Transaction.user_id, func.sum(Transaction.amount).label("rev"))
        .group_by(Transaction.user_id)
        .subquery()
    )
    rev_by_type = (
        db.query(UserSegment.segment_type, func.coalesce(func.sum(revenue_by_user.c.rev), 0))
        .outerjoin(revenue_by_user, UserSegment.user_id == revenue_by_user.c.user_id)
        .group_by(UserSegment.segment_type)
        .all()
    )
    rev_map = {t: r for t, r in rev_by_type}

    segments = []
    for seg_type, cnt in type_rows:
        pct = round(cnt / total_users * 100, 1) if total_users else 0
        rev = rev_map.get(seg_type, 0) or 0
        rev_pct = round(rev / total_revenue * 100, 1) if total_revenue else 0
        name_cn = {"core": "核心用户群", "potential": "潜力用户群", "low_value": "低价值用户群"}.get(seg_type, seg_type)
        segments.append({
            "segment_type": seg_type,
            "name_cn": name_cn,
            "user_count": cnt,
            "user_pct": pct,
            "revenue": round(rev, 2),
            "revenue_pct": rev_pct,
        })
    return {"total_users": total_users, "total_revenue": round(total_revenue, 2), "segments": segments}


@router.get("/comparison")
def get_comparison(db: Session = Depends(get_db)):
    """三类用户多指标对比：user_count, user_pct, revenue, revenue_pct, avg_order, avg_frequency"""
    total_users = db.query(func.count(UserSegment.id)).scalar() or 0
    total_revenue = db.query(func.coalesce(func.sum(Transaction.amount), 0)).scalar() or 0
    if not total_users:
        return {"segments": []}

    type_rows = db.query(UserSegment.segment_type, func.count(UserSegment.id)).group_by(UserSegment.segment_type).all()
    revenue_by_user = (
        db.query(Transaction.user_id, func.sum(Transaction.amount).label("rev"))
        .group_by(Transaction.user_id)
        .subquery()
    )
    rev_by_type = (
        db.query(UserSegment.segment_type, func.coalesce(func.sum(revenue_by_user.c.rev), 0))
        .outerjoin(revenue_by_user, UserSegment.user_id == revenue_by_user.c.user_id)
        .group_by(UserSegment.segment_type)
        .all()
    )
    rev_map = {t: r for t, r in rev_by_type}

    # 按 segment_type 求人均频次：user_segment 关联 rfm_score
    freq_by_type = (
        db.query(UserSegment.segment_type, func.avg(RfmScore.frequency).label("avg_freq"))
        .join(RfmScore, UserSegment.user_id == RfmScore.user_id)
        .group_by(UserSegment.segment_type)
        .all()
    )
    avg_freq_map = {t: float(f or 0) for t, f in freq_by_type}

    name_cn_map = {"core": "核心用户群", "potential": "潜力用户群", "low_value": "低价值用户群"}
    segments = []
    for seg_type, cnt in type_rows:
        pct = round(cnt / total_users * 100, 1) if total_users else 0
        rev = rev_map.get(seg_type, 0) or 0
        rev_pct = round(rev / total_revenue * 100, 1) if total_revenue else 0
        avg_order = round(rev / cnt, 2) if cnt else 0
        avg_frequency = round(avg_freq_map.get(seg_type, 0), 1)
        segments.append({
            "segment_type": seg_type,
            "name_cn": name_cn_map.get(seg_type, seg_type),
            "user_count": cnt,
            "user_pct": pct,
            "revenue": round(rev, 2),
            "revenue_pct": rev_pct,
            "avg_order": avg_order,
            "avg_frequency": avg_frequency,
        })
    return {"segments": segments}


@router.get("/{segment_type}")
def get_segment_detail(segment_type: str, db: Session = Depends(get_db)):
    if segment_type not in ("core", "potential", "low_value"):
        return {"detail": None}
    defs = db.query(SegmentDefinition).filter(SegmentDefinition.segment_type == segment_type).order_by(SegmentDefinition.sort_order).all()
    subtype_counts = (
        db.query(UserSegment.subtype, func.count(UserSegment.id))
        .filter(UserSegment.segment_type == segment_type)
        .group_by(UserSegment.subtype)
        .all()
    )
    count_map = {s: c for s, c in subtype_counts}
    name_cn = {"core": "核心用户群", "potential": "潜力用户群", "low_value": "低价值用户群"}.get(segment_type)
    items = []
    for d in defs:
        items.append({
            "subtype": d.subtype,
            "name_cn": d.name_cn,
            "description": d.description,
            "features": d.features,
            "strategy": d.strategy,
            "user_count": count_map.get(d.subtype, 0),
        })
    return {"segment_type": segment_type, "name_cn": name_cn, "items": items}
