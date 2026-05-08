# 企微价值分层 API | v1 jiajing(jiajing@163.com)

import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import User, WecomStats

logger = logging.getLogger(__name__)
router = APIRouter()

# 价值综合分 = 互动×0.3 + 转化×0.4 + 社交/100×0.3；按综合分降序，前20%为高价值
TIER_BOUNDS = [
    ("high", "高价值", 0.0, 0.20),
    ("mid_high", "中高", 0.20, 0.40),
    ("mid", "中", 0.40, 0.60),
    ("mid_low", "中低", 0.60, 0.80),
    ("low", "低", 0.80, 1.01),
]


@router.get("/value-tiers")
def get_value_tiers(db: Session = Depends(get_db)):
    """企微好友按综合分分五档，返回各档人数、占比、平均互动/转化/社交分"""
    rows = (
        db.query(
            WecomStats.user_id,
            WecomStats.engagement_rate,
            WecomStats.conversion_rate,
            WecomStats.social_score,
        )
        .all()
    )
    if not rows:
        return {"tiers": []}

    # 综合分 0~1：engagement_rate 0~1, conversion_rate 0~1, social_score 0~100
    scores = []
    for r in rows:
        composite = r.engagement_rate * 0.3 + r.conversion_rate * 0.4 + (r.social_score or 0) / 100 * 0.3
        scores.append((r.user_id, composite, r.engagement_rate, r.conversion_rate, r.social_score or 0))
    scores.sort(key=lambda x: x[1], reverse=True)
    n = len(scores)

    tiers = []
    start = 0
    for tier_key, tier_name, pct_low, pct_high in TIER_BOUNDS:
        end_idx = min(n, max(start, int(n * pct_high)))
        if start >= end_idx:
            tiers.append({
                "tier_key": tier_key,
                "tier_name": tier_name,
                "user_count": 0,
                "user_pct": 0.0,
                "avg_engagement_rate": 0.0,
                "avg_conversion_rate": 0.0,
                "avg_social_score": 0.0,
            })
            continue
        chunk = scores[start:end_idx]
        count = len(chunk)
        pct = round(count / n * 100, 1) if n else 0
        avg_eng = sum(x[2] for x in chunk) / count if count else 0
        avg_conv = sum(x[3] for x in chunk) / count if count else 0
        avg_soc = sum(x[4] for x in chunk) / count if count else 0
        tiers.append({
            "tier_key": tier_key,
            "tier_name": tier_name,
            "user_count": count,
            "user_pct": pct,
            "avg_engagement_rate": round(avg_eng, 4),
            "avg_conversion_rate": round(avg_conv, 4),
            "avg_social_score": round(avg_soc, 2),
        })
        start = end_idx

    return {"tiers": tiers}


@router.get("/summary")
def get_wecom_summary(db: Session = Depends(get_db)):
    """企微好友总数、高价值用户数（前20%）、高价值占比"""
    wecom_total = db.query(func.count(User.id)).filter(User.is_wecom_friend == True).scalar() or 0
    if wecom_total == 0:
        return {"wecom_total": 0, "high_value_count": 0, "high_value_pct": 0.0}

    rows = (
        db.query(
            WecomStats.engagement_rate,
            WecomStats.conversion_rate,
            WecomStats.social_score,
        )
        .all()
    )
    scores = [
        r.engagement_rate * 0.3 + r.conversion_rate * 0.4 + (r.social_score or 0) / 100 * 0.3
        for r in rows
    ]
    scores.sort(reverse=True)
    high_count = max(1, int(len(scores) * 0.20))
    high_value_count = high_count
    high_value_pct = round(high_value_count / wecom_total * 100, 1)
    return {
        "wecom_total": wecom_total,
        "high_value_count": high_value_count,
        "high_value_pct": high_value_pct,
    }
