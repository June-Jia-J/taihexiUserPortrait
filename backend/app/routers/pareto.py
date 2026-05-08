# 帕累托 API | v1 jiajing(jiajing@163.com)

import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import Transaction

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/data")
def get_pareto_data(db: Session = Depends(get_db)):
    user_totals = (
        db.query(Transaction.user_id, func.sum(Transaction.amount).label("total"))
        .group_by(Transaction.user_id)
        .all()
    )
    user_totals.sort(key=lambda x: x[1] or 0, reverse=True)
    total_revenue = sum(t[1] or 0 for t in user_totals)
    total_users = len(user_totals)
    if not total_users or not total_revenue:
        return {"data": []}

    # 分组：每档 10% 用户，revenue 为该档营收，cumulative_pct 为累计营收占比
    buckets = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
    result = []
    cum_revenue = 0
    for pct in buckets:
        n_start = int(total_users * (pct - 0.1)) if pct > 0.1 else 0
        n_end = max(1, int(total_users * pct))
        group_revenue = sum(user_totals[i][1] or 0 for i in range(n_start, min(n_end, len(user_totals))))
        cum_revenue += group_revenue
        rev_pct = round(group_revenue / total_revenue * 100, 1) if total_revenue else 0
        cum_pct = round(cum_revenue / total_revenue * 100, 1) if total_revenue else 0
        result.append({
            "group_name": f"前{int(pct*100)}%用户",
            "user_count": n_end - n_start,
            "revenue": round(group_revenue, 2),
            "revenue_pct": rev_pct,
            "cumulative_pct": cum_pct,
        })
    return {"data": result}
