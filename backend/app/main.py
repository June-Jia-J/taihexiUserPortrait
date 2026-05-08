# FastAPI 应用入口 | v1 jiajing(jiajing@163.com)

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import get_db, init_db
from app.routers import dashboard, pareto, rfm, segments, portrait, wecom, store_relation, contribution, member_lifecycle, behavior

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield
    # shutdown if needed


app = FastAPI(title="泰合玺用户画像 API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])
app.include_router(pareto.router, prefix="/api/pareto", tags=["pareto"])
app.include_router(rfm.router, prefix="/api/rfm", tags=["rfm"])
app.include_router(segments.router, prefix="/api/segments", tags=["segments"])
app.include_router(portrait.router, prefix="/api/portrait", tags=["portrait"])
app.include_router(wecom.router, prefix="/api/wecom", tags=["wecom"])
app.include_router(store_relation.router, prefix="/api/store-relation", tags=["store-relation"])
app.include_router(contribution.router, prefix="/api/contribution", tags=["contribution"])
app.include_router(member_lifecycle.router, prefix="/api/member-lifecycle", tags=["member-lifecycle"])
app.include_router(behavior.router, prefix="/api/behavior", tags=["behavior"])


@app.get("/health")
def health():
    return {"status": "ok"}
