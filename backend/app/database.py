# 数据库连接与会话
# 修订: v1 | jiajing(jiajing@163.com)

import os
import logging
from sqlalchemy import create_engine
from sqlalchemy import text, inspect
from sqlalchemy.orm import sessionmaker, declarative_base

logger = logging.getLogger(__name__)

# 默认 SQLite，可通过环境变量覆盖（如 MySQL URL）
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./data/user_portrait.db",
)

# 使用 connect_args 仅对 SQLite 生效，避免多线程问题
connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False
    # 确保目录存在
    path = DATABASE_URL.replace("sqlite:///", "")
    if "/" in path or "\\" in path:
        dir_path = os.path.dirname(path)
        if dir_path and not os.path.isdir(dir_path):
            os.makedirs(dir_path, exist_ok=True)

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    echo=False,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """依赖注入用：返回 DB 会话，用毕关闭。"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """创建所有表（无迁移时使用）。"""
    from app import models  # noqa: F401 - 注册所有模型到 Base.metadata
    Base.metadata.create_all(bind=engine)
    _run_sqlite_migrations()
    logger.info("数据库表已创建")


def _sqlite_has_column(inspector, table_name: str, column_name: str) -> bool:
    try:
        cols = inspector.get_columns(table_name)
    except Exception:
        return False
    return any(c.get("name") == column_name for c in cols)


def _sqlite_add_column_if_missing(conn, inspector, table_name: str, column_def_sql: str, column_name: str):
    if _sqlite_has_column(inspector, table_name, column_name):
        return False
    # SQLite 保留字（如 transaction）须用双引号括起
    quoted = f'"{table_name}"'
    conn.execute(text(f"ALTER TABLE {quoted} ADD COLUMN {column_def_sql}"))
    return True


def _run_sqlite_migrations():
    """
    轻量迁移（仅 SQLite）：
    - 为已有表补充新增列（SQLite create_all 不会 ALTER TABLE）
    - 新表由 create_all 自动创建
    """
    if not str(DATABASE_URL).startswith("sqlite"):
        return

    try:
        insp = inspect(engine)
        with engine.begin() as conn:
            changed = 0

            # user 新增字段（阶段二/三）
            if insp.has_table("user"):
                changed += 1 if _sqlite_add_column_if_missing(conn, insp, "user", "referrer_id INTEGER", "referrer_id") else 0
                changed += 1 if _sqlite_add_column_if_missing(conn, insp, "user", "member_level VARCHAR(32)", "member_level") else 0
                changed += 1 if _sqlite_add_column_if_missing(conn, insp, "user", "level_updated_at DATETIME", "level_updated_at") else 0
                changed += 1 if _sqlite_add_column_if_missing(conn, insp, "user", "balance FLOAT DEFAULT 0.0", "balance") else 0
                changed += 1 if _sqlite_add_column_if_missing(conn, insp, "user", "card_quota INTEGER DEFAULT 0", "card_quota") else 0
                changed += 1 if _sqlite_add_column_if_missing(conn, insp, "user", "points INTEGER DEFAULT 0", "points") else 0

            # transaction 新增字段（阶段四）
            if insp.has_table("transaction"):
                changed += 1 if _sqlite_add_column_if_missing(conn, insp, "transaction", "therapist_id INTEGER", "therapist_id") else 0
                changed += 1 if _sqlite_add_column_if_missing(conn, insp, "transaction", "rating INTEGER", "rating") else 0
                changed += 1 if _sqlite_add_column_if_missing(conn, insp, "transaction", "payment_method VARCHAR(16)", "payment_method") else 0
                changed += 1 if _sqlite_add_column_if_missing(conn, insp, "transaction", "is_stored_value BOOLEAN DEFAULT 0", "is_stored_value") else 0
                changed += 1 if _sqlite_add_column_if_missing(conn, insp, "transaction", "coupon_used BOOLEAN DEFAULT 0", "coupon_used") else 0

        if changed:
            logger.info("SQLite 轻量迁移完成：新增/补齐 %d 个字段", changed)
    except Exception as e:
        logger.exception("SQLite 轻量迁移失败（将继续启动）：%s", e)
