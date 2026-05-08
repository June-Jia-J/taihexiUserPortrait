# RFM API | v1 jiajing(jiajing@163.com)

import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import RfmScore

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/distribution")
def get_distribution(db: Session = Depends(get_db)):
    total = db.query(func.count(RfmScore.id)).scalar() or 0
    r_dist = dict(db.query(RfmScore.r_score, func.count(RfmScore.id)).group_by(RfmScore.r_score).all())
    f_dist = dict(db.query(RfmScore.f_score, func.count(RfmScore.id)).group_by(RfmScore.f_score).all())
    m_dist = dict(db.query(RfmScore.m_score, func.count(RfmScore.id)).group_by(RfmScore.m_score).all())
    type_rows = db.query(RfmScore.rfm_type, func.count(RfmScore.id)).group_by(RfmScore.rfm_type).all()
    type_dist = [{"rfm_type": t, "count": c, "pct": round(c / total * 100, 1) if total else 0} for t, c in type_rows]

    return {
        "total": total,
        "r_score_dist": {str(k): v for k, v in r_dist.items()},
        "f_score_dist": {str(k): v for k, v in f_dist.items()},
        "m_score_dist": {str(k): v for k, v in m_dist.items()},
        "rfm_type_dist": type_dist,
    }


@router.get("/heatmap")
def get_heatmap(db: Session = Depends(get_db)):
    # R x F 热力： (r_score, f_score) -> count
    rows = (
        db.query(RfmScore.r_score, RfmScore.f_score, func.count(RfmScore.id))
        .group_by(RfmScore.r_score, RfmScore.f_score)
        .all()
    )
    heatmap_rf = []
    for r, f, c in rows:
        heatmap_rf.append({"r_score": r, "f_score": f, "count": c})
    return {"heatmap_rf": heatmap_rf}
