# 用户画像详情 API | v1 jiajing(jiajing@163.com)

import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import UserSegment, RfmScore, SegmentDefinition

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/core")
def get_portrait_core(db: Session = Depends(get_db)):
    # 核心用户按近365天消费频次分 5 档（从高到低）
    subq = (
        db.query(UserSegment.user_id)
        .filter(UserSegment.segment_type == "core")
        .subquery()
    )
    rows = (
        db.query(RfmScore.frequency, RfmScore.monetary, RfmScore.user_id)
        .join(subq, RfmScore.user_id == subq.c.user_id)
        .all()
    )
    if not rows:
        return {"tiers": []}
    rows.sort(key=lambda x: (x[0], x[1]), reverse=True)
    n = len(rows)
    step = max(1, n // 5)
    tiers = []
    labels = ["一档（最高频）", "二档", "三档", "四档", "五档（相对低频）"]
    for i in range(5):
        start = i * step
        end = (i + 1) * step if i < 4 else n
        chunk = rows[start:end]
        if not chunk:
            continue
        count = len(chunk)
        avg_f = sum(r[0] for r in chunk) / count
        avg_m = sum(r[1] for r in chunk) / count
        tiers.append({
            "tier": i + 1,
            "label": labels[i],
            "user_count": count,
            "avg_frequency": round(avg_f, 1),
            "avg_monetary": round(avg_m, 2),
            "feature": f"年均消费约{round(avg_m,0)}元，到店约{round(avg_f,0)}次",
        })
    return {"tiers": tiers}


@router.get("/potential")
def get_portrait_potential(db: Session = Depends(get_db)):
    defs = db.query(SegmentDefinition).filter(SegmentDefinition.segment_type == "potential").order_by(SegmentDefinition.sort_order).all()
    subtype_counts = (
        db.query(UserSegment.subtype, func.count(UserSegment.id))
        .filter(UserSegment.segment_type == "potential")
        .group_by(UserSegment.subtype)
        .all()
    )
    count_map = {s: c for s, c in subtype_counts}
    items = [{
        "subtype": d.subtype,
        "name_cn": d.name_cn,
        "description": d.description,
        "features": d.features,
        "strategy": d.strategy,
        "user_count": count_map.get(d.subtype, 0),
    } for d in defs]
    return {"items": items}


@router.get("/low-value")
def get_portrait_low_value(db: Session = Depends(get_db)):
    defs = db.query(SegmentDefinition).filter(SegmentDefinition.segment_type == "low_value").order_by(SegmentDefinition.sort_order).all()
    subtype_counts = (
        db.query(UserSegment.subtype, func.count(UserSegment.id))
        .filter(UserSegment.segment_type == "low_value")
        .group_by(UserSegment.subtype)
        .all()
    )
    count_map = {s: c for s, c in subtype_counts}
    items = [{
        "subtype": d.subtype,
        "name_cn": d.name_cn,
        "description": d.description,
        "features": d.features,
        "strategy": d.strategy,
        "user_count": count_map.get(d.subtype, 0),
    } for d in defs]
    return {"items": items}
