# 行为偏好 API | v1 jiajing(jiajing@163.com)

import logging

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, case, Integer

from app.database import get_db
from app.models import Appointment, Transaction, Therapist, User

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/appointment")
def appointment_behavior(db: Session = Depends(get_db)):
    total = db.query(func.count(Appointment.id)).scalar() or 0
    if total == 0:
        return {"by_channel": [], "by_period": [], "cancel_rate": 0.0}

    channel_rows = (
        db.query(Appointment.channel, func.count(Appointment.id))
        .group_by(Appointment.channel)
        .all()
    )
    by_channel = [{"channel": c, "count": int(cnt or 0)} for c, cnt in channel_rows]
    by_channel.sort(key=lambda x: x["count"], reverse=True)

    cancel_cnt = db.query(func.count(Appointment.id)).filter(Appointment.cancelled == True).scalar() or 0
    cancel_rate = round(cancel_cnt / total * 100, 1) if total else 0.0

    # 时段：上午(10-12)、下午(13-17)、晚上(18-21)、其他（cast 需用 TypeEngine 的 Integer，不能用 func.integer）
    hour = func.cast(func.strftime("%H", Appointment.scheduled_at), Integer)
    period = case(
        (hour.between(10, 12), "上午"),
        (hour.between(13, 17), "下午"),
        (hour.between(18, 21), "晚上"),
        else_="其他",
    ).label("period")
    period_rows = (
        db.query(period, func.count(Appointment.id))
        .group_by(period)
        .all()
    )
    by_period_map = {p: int(c or 0) for p, c in period_rows}
    order = ["上午", "下午", "晚上", "其他"]
    by_period = [{"period": p, "count": by_period_map.get(p, 0)} for p in order]

    return {"by_channel": by_channel, "by_period": by_period, "cancel_rate": cancel_rate}


@router.get("/therapist")
def therapist_behavior(db: Session = Depends(get_db), top_n: int = 10):
    # 技师偏好 TopN（按交易次数）
    rows = (
        db.query(Transaction.therapist_id, func.count(Transaction.id).label("cnt"))
        .filter(Transaction.therapist_id.isnot(None))
        .group_by(Transaction.therapist_id)
        .order_by(func.count(Transaction.id).desc())
        .limit(max(1, min(int(top_n), 50)))
        .all()
    )
    therapist_ids = [int(tid) for tid, _ in rows if tid is not None]
    name_rows = db.query(Therapist.id, Therapist.name).filter(Therapist.id.in_(therapist_ids)).all() if therapist_ids else []
    name_map = {int(i): n for i, n in name_rows}
    top_therapists = [{"therapist_id": int(tid), "therapist_name": name_map.get(int(tid), ""), "count": int(cnt or 0)} for tid, cnt in rows]

    # 评价分布（1-5）
    rating_rows = (
        db.query(Transaction.rating, func.count(Transaction.id))
        .filter(Transaction.rating.isnot(None))
        .group_by(Transaction.rating)
        .all()
    )
    rating_map = {int(r): int(c or 0) for r, c in rating_rows if r is not None}
    rating_distribution = [{"rating": i, "count": rating_map.get(i, 0)} for i in [1, 2, 3, 4, 5]]

    # 固定技师选择率（简化）：对每个用户，top1技师次数 / 有技师交易次数，取平均
    user_t_rows = (
        db.query(Transaction.user_id, Transaction.therapist_id, func.count(Transaction.id).label("cnt"))
        .filter(Transaction.therapist_id.isnot(None))
        .group_by(Transaction.user_id, Transaction.therapist_id)
        .all()
    )
    if not user_t_rows:
        return {
            "top_therapists": top_therapists,
            "rating_distribution": rating_distribution,
            "avg_fixed_rate": 0.0,
            "high_fixed_user_pct": 0.0,
        }

    # 聚合每用户总次数与top1次数
    total_by_user = {}
    top1_by_user = {}
    for uid, tid, cnt in user_t_rows:
        uid = int(uid)
        cnt = int(cnt or 0)
        total_by_user[uid] = total_by_user.get(uid, 0) + cnt
        top1_by_user[uid] = max(top1_by_user.get(uid, 0), cnt)

    ratios = []
    high_fixed = 0
    for uid, tot in total_by_user.items():
        if tot <= 0:
            continue
        r = top1_by_user.get(uid, 0) / tot
        ratios.append(r)
        if r >= 0.6:
            high_fixed += 1

    avg_fixed_rate = round((sum(ratios) / len(ratios)) * 100, 1) if ratios else 0.0
    total_users = db.query(func.count(User.id)).scalar() or 0
    high_fixed_user_pct = round(high_fixed / total_users * 100, 1) if total_users else 0.0

    return {
        "top_therapists": top_therapists,
        "rating_distribution": rating_distribution,
        "avg_fixed_rate": avg_fixed_rate,
        "high_fixed_user_pct": high_fixed_user_pct,
    }


@router.get("/payment")
def payment_behavior(db: Session = Depends(get_db)):
    total_tx = db.query(func.count(Transaction.id)).scalar() or 0
    if total_tx == 0:
        return {"by_method": [], "stored_value_user_pct": 0.0, "coupon_use_pct": 0.0}

    method_rows = (
        db.query(Transaction.payment_method, func.count(Transaction.id))
        .group_by(Transaction.payment_method)
        .all()
    )
    by_method = []
    for m, cnt in method_rows:
        cnt = int(cnt or 0)
        pct = round(cnt / total_tx * 100, 1) if total_tx else 0.0
        by_method.append({"method": m or "未知", "count": cnt, "pct": pct})
    by_method.sort(key=lambda x: x["count"], reverse=True)

    # 储值用户占比：有任意一笔交易 is_stored_value=True 的用户 / 总用户
    stored_users = (
        db.query(func.count(func.distinct(Transaction.user_id)))
        .filter(Transaction.is_stored_value == True)
        .scalar()
    ) or 0
    total_users = db.query(func.count(User.id)).scalar() or 0
    stored_value_user_pct = round(stored_users / total_users * 100, 1) if total_users else 0.0

    coupon_tx = db.query(func.count(Transaction.id)).filter(Transaction.coupon_used == True).scalar() or 0
    coupon_use_pct = round(coupon_tx / total_tx * 100, 1) if total_tx else 0.0

    return {
        "by_method": by_method,
        "stored_value_user_pct": stored_value_user_pct,
        "coupon_use_pct": coupon_use_pct,
    }

