# 贡献度分析 API | v1 jiajing(jiajing@163.com)

import logging
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import Transaction, User

logger = logging.getLogger(__name__)
router = APIRouter()


BUCKETS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
DEFAULT_PROFIT_RATIO = 0.40  # 利润=营收×0.40


def _build_pareto_buckets(user_amounts: list[tuple[int, float]], total_amount: float, amount_key: str):
    """按用户金额排序后，按每 10% 用户分桶，输出帕累托结构"""
    user_amounts.sort(key=lambda x: x[1] or 0, reverse=True)
    total_users = len(user_amounts)
    if not total_users or not total_amount:
        return []

    result = []
    cum_amount = 0.0
    for pct in BUCKETS:
        n_start = int(total_users * (pct - 0.1)) if pct > 0.1 else 0
        n_end = max(1, int(total_users * pct))
        group_amount = sum(user_amounts[i][1] or 0 for i in range(n_start, min(n_end, total_users)))
        cum_amount += group_amount
        group_pct = round(group_amount / total_amount * 100, 1) if total_amount else 0
        cum_pct = round(cum_amount / total_amount * 100, 1) if total_amount else 0
        result.append(
            {
                "group_name": f"前{int(pct * 100)}%用户",
                "user_count": n_end - n_start,
                amount_key: round(group_amount, 2),
                f"{amount_key}_pct": group_pct,
                "cumulative_pct": cum_pct,
            }
        )
    return result


def _top80_user_count(user_amounts: list[tuple[int, float]], total_amount: float) -> int:
    """按金额降序累计到 80% 时的用户数（用于 summary 的 Top20% 等近似口径）"""
    if not user_amounts or not total_amount:
        return 0
    user_amounts.sort(key=lambda x: x[1] or 0, reverse=True)
    cum = 0.0
    count = 0
    for _, amt in user_amounts:
        cum += amt or 0
        count += 1
        if cum >= total_amount * 0.8:
            break
    return count


@router.get("/revenue")
def revenue_contribution(db: Session = Depends(get_db)):
    user_totals = (
        db.query(Transaction.user_id, func.sum(Transaction.amount).label("total"))
        .group_by(Transaction.user_id)
        .all()
    )
    total_revenue = sum(t[1] or 0 for t in user_totals)
    data = _build_pareto_buckets([(u, float(v or 0)) for u, v in user_totals], float(total_revenue), "revenue")
    return {"data": data}


@router.get("/profit")
def profit_contribution(db: Session = Depends(get_db)):
    user_totals = (
        db.query(Transaction.user_id, func.sum(Transaction.amount).label("total"))
        .group_by(Transaction.user_id)
        .all()
    )
    user_profits = [(u, float((v or 0) * DEFAULT_PROFIT_RATIO)) for u, v in user_totals]
    total_profit = sum(v for _, v in user_profits)
    data = _build_pareto_buckets(user_profits, float(total_profit), "profit")
    return {"data": data, "profit_ratio": DEFAULT_PROFIT_RATIO}


@router.get("/growth")
def growth_contribution(db: Session = Depends(get_db)):
    """增长贡献：近 6 个月消费额 - 前 6 个月消费额（仅保留正增长用户）"""
    now = datetime.utcnow()
    end_curr = now
    start_curr = now - timedelta(days=180)
    start_prev = now - timedelta(days=360)
    end_prev = start_curr

    curr = (
        db.query(Transaction.user_id, func.coalesce(func.sum(Transaction.amount), 0).label("amt"))
        .filter(Transaction.created_at >= start_curr, Transaction.created_at <= end_curr)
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
    user_ids = set(curr_map.keys()) | set(prev_map.keys())

    user_growth = []
    for uid in user_ids:
        g = curr_map.get(uid, 0.0) - prev_map.get(uid, 0.0)
        if g > 0:
            user_growth.append((uid, g))
    total_growth = sum(v for _, v in user_growth)
    data = _build_pareto_buckets(user_growth, float(total_growth), "growth_amount")
    return {"data": data, "window_days": 180}


@router.get("/referral")
def referral_contribution(db: Session = Depends(get_db), top_n: int = 20):
    """转介绍贡献：按 referrer_id 汇总带新人数与新客后续消费"""
    rows = (
        db.query(User.referrer_id, func.count(User.id).label("ref_cnt"))
        .filter(User.referrer_id.isnot(None))
        .group_by(User.referrer_id)
        .all()
    )
    if not rows:
        return {"top_referrers": [], "total_referral_users": 0, "total_referral_revenue": 0.0}

    ref_counts = {int(ref_id): int(cnt) for ref_id, cnt in rows if ref_id is not None}
    ref_ids = list(ref_counts.keys())

    # 新客消费：按被推荐人(user.referrer_id = referrer)关联 transaction 汇总
    revenue_rows = (
        db.query(User.referrer_id, func.coalesce(func.sum(Transaction.amount), 0).label("rev"))
        .join(Transaction, Transaction.user_id == User.id)
        .filter(User.referrer_id.isnot(None))
        .group_by(User.referrer_id)
        .all()
    )
    ref_rev = {int(ref_id): float(rev or 0) for ref_id, rev in revenue_rows if ref_id is not None}

    name_rows = db.query(User.id, User.name).filter(User.id.in_(ref_ids)).all()
    name_map = {int(uid): name for uid, name in name_rows}

    items = []
    for ref_id in ref_ids:
        items.append(
            {
                "user_id": ref_id,
                "referrer_name": name_map.get(ref_id, ""),
                "referral_count": ref_counts.get(ref_id, 0),
                "referral_revenue": round(ref_rev.get(ref_id, 0.0), 2),
            }
        )
    items.sort(key=lambda x: (x["referral_count"], x["referral_revenue"]), reverse=True)

    total_referral_users = sum(x["referral_count"] for x in items)
    total_referral_revenue = round(sum(x["referral_revenue"] for x in items), 2)
    return {
        "top_referrers": items[: max(1, min(int(top_n), 100))],
        "total_referral_users": total_referral_users,
        "total_referral_revenue": total_referral_revenue,
    }


@router.get("/summary")
def contribution_summary(db: Session = Depends(get_db)):
    # revenue
    user_totals = (
        db.query(Transaction.user_id, func.sum(Transaction.amount).label("total"))
        .group_by(Transaction.user_id)
        .all()
    )
    revenue_total = float(sum(t[1] or 0 for t in user_totals))
    revenue_top80_users = _top80_user_count([(u, float(v or 0)) for u, v in user_totals], revenue_total)

    # profit
    user_profits = [(u, float((v or 0) * DEFAULT_PROFIT_RATIO)) for u, v in user_totals]
    profit_total = float(sum(v for _, v in user_profits))
    profit_top80_users = _top80_user_count(user_profits, profit_total)

    # growth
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
    user_ids = set(curr_map.keys()) | set(prev_map.keys())
    growth = []
    for uid in user_ids:
        g = curr_map.get(uid, 0.0) - prev_map.get(uid, 0.0)
        if g > 0:
            growth.append((uid, g))
    growth_total = float(sum(v for _, v in growth))
    growth_top80_users = _top80_user_count(growth, growth_total)

    # referral
    ref_rows = (
        db.query(User.referrer_id, func.count(User.id).label("ref_cnt"))
        .filter(User.referrer_id.isnot(None))
        .group_by(User.referrer_id)
        .all()
    )
    referral_top_count = len(ref_rows)

    return {
        "revenue_top20_pct_user_count": revenue_top80_users,
        "profit_top20_pct_user_count": profit_top80_users,
        "growth_top20_pct_user_count": growth_top80_users,
        "referral_top_count": referral_top_count,
    }

