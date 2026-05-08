# 仪表盘 API | v1 jiajing(jiajing@163.com)

import logging
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import User, Store, Transaction

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/summary")
def get_summary(db: Session = Depends(get_db)):
    total_users = db.query(func.count(User.id)).scalar() or 0
    wecom_count = db.query(func.count(User.id)).filter(User.is_wecom_friend == True).scalar() or 0
    store_count = db.query(func.count(Store.id)).scalar() or 0
    total_revenue = db.query(func.coalesce(func.sum(Transaction.amount), 0)).scalar() or 0
    tx_count = db.query(func.count(Transaction.id)).scalar() or 0
    avg_order = round(total_revenue / tx_count, 2) if tx_count else 0

    # 核心用户：贡献约 80% 营收的用户数（按用户累计消费排序，取累计占比达 80% 的用户数）
    user_revenue = (
        db.query(Transaction.user_id, func.sum(Transaction.amount).label("total"))
        .group_by(Transaction.user_id)
        .all()
    )
    user_revenue.sort(key=lambda x: x[1] or 0, reverse=True)
    cum = 0
    core_count = 0
    for uid, rev in user_revenue:
        cum += rev or 0
        core_count += 1
        if total_revenue and cum >= total_revenue * 0.8:
            break
    core_pct = round(core_count / total_users * 100, 1) if total_users else 0

    # 性别分布
    gender_rows = db.query(User.gender, func.count(User.id)).group_by(User.gender).all()
    gender_dist = {r[0]: r[1] for r in gender_rows}

    # 年龄分段：22-30, 31-40, 41-50, 51+
    age_buckets = {"22-30": 0, "31-40": 0, "41-50": 0, "51+": 0}
    age_rows = db.query(User.age).all()
    for (age,) in age_rows:
        if age <= 30:
            age_buckets["22-30"] += 1
        elif age <= 40:
            age_buckets["31-40"] += 1
        elif age <= 50:
            age_buckets["41-50"] += 1
        else:
            age_buckets["51+"] += 1

    return {
        "total_users": total_users,
        "wecom_count": wecom_count,
        "store_count": store_count,
        "total_revenue": round(total_revenue, 2),
        "avg_order": avg_order,
        "core_user_count": core_count,
        "core_user_pct": core_pct,
        "gender_dist": gender_dist,
        "age_dist": age_buckets,
    }


@router.get("/trends")
def get_trends(db: Session = Depends(get_db)):
    from datetime import date
    today = date.today()
    result = []
    for i in range(5, -1, -1):  # 最近 6 个月：当前月往前 5,4,3,2,1,0
        year = today.year
        month = today.month - i
        while month <= 0:
            month += 12
            year -= 1
        start = datetime(year, month, 1)
        if month == 12:
            end = datetime(year, 12, 31, 23, 59, 59)
        else:
            end = datetime(year, month + 1, 1) - timedelta(seconds=1)
        rev = (
            db.query(func.coalesce(func.sum(Transaction.amount), 0))
            .filter(Transaction.created_at >= start, Transaction.created_at <= end)
            .scalar()
        ) or 0
        user_count = (
            db.query(func.count(func.distinct(Transaction.user_id)))
            .filter(Transaction.created_at >= start, Transaction.created_at <= end)
            .scalar()
        ) or 0
        result.append({
            "month": start.strftime("%Y-%m"),
            "revenue": round(rev, 2),
            "user_count": user_count,
        })
    return {"trends": result}
