# 门店关联 API | v1 jiajing(jiajing@163.com)

import logging
from collections import defaultdict

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import Transaction, Store

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/favorite-stores")
def get_favorite_stores(db: Session = Depends(get_db)):
    """按用户统计首选门店（消费次数最多的门店），再汇总各门店作为首选的人数"""
    # 每用户每门店消费次数
    user_store_count = (
        db.query(Transaction.user_id, Transaction.store_id, func.count(Transaction.id).label("cnt"))
        .group_by(Transaction.user_id, Transaction.store_id)
        .all()
    )
    # 每用户首选门店：该用户下次数最多的 store_id
    user_favorite = defaultdict(lambda: (None, 0))
    for uid, sid, cnt in user_store_count:
        if cnt > user_favorite[uid][1]:
            user_favorite[uid] = (sid, cnt)
    # 按首选门店汇总人数
    store_user_count = defaultdict(int)
    for uid, (sid, _) in user_favorite.items():
        if sid is not None:
            store_user_count[sid] += 1

    store_ids = list(store_user_count.keys())
    if not store_ids:
        return {"by_store": []}
    stores = db.query(Store.id, Store.name).filter(Store.id.in_(store_ids)).all()
    store_name_map = {s.id: s.name for s in stores}
    by_store = [
        {"store_id": sid, "store_name": store_name_map.get(sid, ""), "user_count": store_user_count[sid]}
        for sid in store_ids
    ]
    by_store.sort(key=lambda x: x["user_count"], reverse=True)
    return {"by_store": by_store}


@router.get("/cross-store")
def get_cross_store(db: Session = Depends(get_db)):
    """按用户统计去过的门店数，返回分布及跨店用户占比、平均跨店数"""
    user_store_count = (
        db.query(Transaction.user_id, func.count(func.distinct(Transaction.store_id)).label("n_stores"))
        .group_by(Transaction.user_id)
        .all()
    )
    if not user_store_count:
        return {
            "distribution": [],
            "cross_store_user_count": 0,
            "cross_store_user_pct": 0.0,
            "avg_stores_per_user": 0.0,
        }

    dist_map = defaultdict(int)
    total_users = len(user_store_count)
    cross_count = 0
    total_stores = 0
    for _, n_stores in user_store_count:
        dist_map[n_stores] += 1
        total_stores += n_stores
        if n_stores >= 2:
            cross_count += 1

    distribution = [
        {"store_count": k, "user_count": v}
        for k, v in sorted(dist_map.items())
    ]
    cross_store_user_pct = round(cross_count / total_users * 100, 1) if total_users else 0
    avg_stores_per_user = round(total_stores / total_users, 2) if total_users else 0
    return {
        "distribution": distribution,
        "cross_store_user_count": cross_count,
        "cross_store_user_pct": cross_store_user_pct,
        "avg_stores_per_user": avg_stores_per_user,
    }
