# 会员生命周期 API | v1 jiajing(jiajing@163.com)

import logging
from datetime import datetime, timedelta, date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import User, Transaction, RfmScore, MemberLevelDefinition

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/level-distribution")
def level_distribution(db: Session = Depends(get_db)):
    defs = db.query(MemberLevelDefinition).order_by(MemberLevelDefinition.sort_order).all()
    def_map = {d.level_key: d for d in defs}

    rows = (
        db.query(User.member_level, func.count(User.id).label("cnt"))
        .group_by(User.member_level)
        .all()
    )
    total = sum(int(c or 0) for _, c in rows) or 0

    dist = []
    # 先按定义顺序输出
    for d in defs:
        cnt = next((int(c or 0) for k, c in rows if k == d.level_key), 0)
        dist.append(
            {
                "level_key": d.level_key,
                "name_cn": d.name_cn,
                "user_count": cnt,
                "user_pct": round(cnt / total * 100, 1) if total else 0.0,
            }
        )

    # 未定义等级兜底
    extra = [(k, int(c or 0)) for k, c in rows if k not in def_map]
    for k, cnt in extra:
        dist.append(
            {
                "level_key": k or "unknown",
                "name_cn": "未知",
                "user_count": cnt,
                "user_pct": round(cnt / total * 100, 1) if total else 0.0,
            }
        )

    return {"distribution": dist}


@router.get("/churn-risk")
def churn_risk(db: Session = Depends(get_db)):
    """流失风险：按 recency_days 分段 + 高风险人数（>180天）"""
    rows = db.query(RfmScore.recency_days).all()
    if not rows:
        return {"distribution": [], "high_risk_count": 0, "high_risk_pct": 0.0}

    buckets = [
        ("0-30天", 0, 30),
        ("31-90天", 31, 90),
        ("91-180天", 91, 180),
        ("181-365天", 181, 365),
        (">365天", 366, 10_000),
    ]
    dist = {name: 0 for name, _, _ in buckets}
    total = len(rows)
    high_risk = 0
    for (r,) in rows:
        r = int(r or 0)
        if r > 180:
            high_risk += 1
        for name, lo, hi in buckets:
            if lo <= r <= hi:
                dist[name] += 1
                break

    distribution = [{"bucket": name, "user_count": dist[name]} for name, _, _ in buckets]
    return {
        "distribution": distribution,
        "high_risk_count": high_risk,
        "high_risk_pct": round(high_risk / total * 100, 1) if total else 0.0,
    }


@router.get("/downgrade-risk")
def downgrade_risk(db: Session = Depends(get_db), limit: int = 50):
    """降级风险：近180天消费 < 前180天×0.7 或 recency_days>90"""
    now = datetime.utcnow()
    start_curr = now - timedelta(days=180)
    start_prev = now - timedelta(days=360)
    end_prev = start_curr

    curr = (
        db.query(Transaction.user_id, func.coalesce(func.sum(Transaction.amount), 0).label("amt"))
        .filter(Transaction.created_at >= start_curr, Transaction.created_at <= now)
        .group_by(Transaction.user_id)
        .all()
    )
    prev = (
        db.query(Transaction.user_id, func.coalesce(func.sum(Transaction.amount), 0).label("amt"))
        .filter(Transaction.created_at >= start_prev, Transaction.created_at < end_prev)
        .group_by(Transaction.user_id)
        .all()
    )
    curr_map = {u: float(a or 0) for u, a in curr}
    prev_map = {u: float(a or 0) for u, a in prev}

    r_rows = db.query(RfmScore.user_id, RfmScore.recency_days).all()
    rec_map = {u: int(r or 0) for u, r in r_rows}

    user_ids = set(curr_map.keys()) | set(prev_map.keys()) | set(rec_map.keys())
    risk_users = []
    for uid in user_ids:
        c = curr_map.get(uid, 0.0)
        p = prev_map.get(uid, 0.0)
        rec = rec_map.get(uid, 0)
        reasons = []
        if p > 0 and c < p * 0.7:
            reasons.append("近6个月消费下降≥30%")
        if rec > 90:
            reasons.append("90天未到店")
        if reasons:
            score = (p - c) + rec * 5  # 粗略排序权重
            risk_users.append((uid, score, "；".join(reasons)))

    total_users = db.query(func.count(User.id)).scalar() or 0
    risk_users.sort(key=lambda x: x[1], reverse=True)
    risk_ids = [u for u, _, _ in risk_users[: max(1, min(int(limit), 200))]]
    if not risk_ids:
        return {"user_count": 0, "user_pct": 0.0, "users": []}

    users = db.query(User.id, User.name, User.member_level).filter(User.id.in_(risk_ids)).all()
    user_map = {u.id: u for u in users}
    reason_map = {uid: reason for uid, _, reason in risk_users}

    result = []
    for uid in risk_ids:
        u = user_map.get(uid)
        if not u:
            continue
        result.append(
            {
                "user_id": uid,
                "name": u.name,
                "member_level": u.member_level,
                "reason": reason_map.get(uid, ""),
            }
        )

    return {
        "user_count": len(risk_users),
        "user_pct": round(len(risk_users) / total_users * 100, 1) if total_users else 0.0,
        "users": result,
    }


@router.get("/upgrade-speed")
def upgrade_speed(db: Session = Depends(get_db)):
    """升级速度（简化口径）：各等级平均在会时长（今天-join_time）"""
    today = date.today()
    rows = db.query(User.member_level, User.join_time).filter(User.join_time.isnot(None)).all()
    if not rows:
        return {"levels": []}

    agg = {}
    for level, join_time in rows:
        key = level or "unknown"
        days = (today - join_time).days if join_time else 0
        if key not in agg:
            agg[key] = {"sum_days": 0, "count": 0}
        agg[key]["sum_days"] += max(0, int(days))
        agg[key]["count"] += 1

    defs = db.query(MemberLevelDefinition).order_by(MemberLevelDefinition.sort_order).all()
    order = [d.level_key for d in defs]
    keys = [k for k in order if k in agg] + [k for k in agg.keys() if k not in order]

    levels = []
    for k in keys:
        c = agg[k]["count"]
        avg_days = agg[k]["sum_days"] / c if c else 0
        name_cn = next((d.name_cn for d in defs if d.level_key == k), "未知")
        levels.append({"level_key": k, "name_cn": name_cn, "avg_days_since_join": round(avg_days, 1), "user_count": c})

    return {"levels": levels}


@router.get("/benefit-usage")
def benefit_usage(db: Session = Depends(get_db)):
    """权益使用概况（简化字段）：balance/card_quota/points"""
    total = db.query(func.count(User.id)).scalar() or 0
    if total == 0:
        return {
            "total_users": 0,
            "balance_user_count": 0,
            "balance_user_pct": 0.0,
            "card_user_count": 0,
            "card_user_pct": 0.0,
            "points_user_count": 0,
            "points_user_pct": 0.0,
            "points_distribution": [],
        }

    balance_cnt = db.query(func.count(User.id)).filter(User.balance > 0).scalar() or 0
    card_cnt = db.query(func.count(User.id)).filter(User.card_quota > 0).scalar() or 0
    points_cnt = db.query(func.count(User.id)).filter(User.points > 0).scalar() or 0

    # 积分分布
    points_rows = db.query(User.points).all()
    buckets = [
        ("0", 0, 0),
        ("1-500", 1, 500),
        ("501-2000", 501, 2000),
        ("2001-8000", 2001, 8000),
        (">8000", 8001, 10_000_000),
    ]
    dist = {name: 0 for name, _, _ in buckets}
    for (p,) in points_rows:
        p = int(p or 0)
        for name, lo, hi in buckets:
            if lo <= p <= hi:
                dist[name] += 1
                break
    points_distribution = [{"bucket": name, "user_count": dist[name]} for name, _, _ in buckets]

    return {
        "total_users": total,
        "balance_user_count": balance_cnt,
        "balance_user_pct": round(balance_cnt / total * 100, 1),
        "card_user_count": card_cnt,
        "card_user_pct": round(card_cnt / total * 100, 1),
        "points_user_count": points_cnt,
        "points_user_pct": round(points_cnt / total * 100, 1),
        "points_distribution": points_distribution,
    }

