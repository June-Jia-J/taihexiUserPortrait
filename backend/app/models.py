# SQLAlchemy 数据模型 - 覆盖需求文档 6.1 / 6.2 基础数据与分析数据
# 修订: v1 | jiajing(jiajing@163.com)

from datetime import datetime, date
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, Date, ForeignKey, Text,
)
from sqlalchemy.orm import relationship

from app.database import Base


class Store(Base):
    """门店"""
    __tablename__ = "store"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(64), nullable=False)
    city = Column(String(32), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    transactions = relationship("Transaction", back_populates="store")


class User(Base):
    """用户（仅普通消费人群：非黄牛、非员工）"""
    __tablename__ = "user"

    id = Column(Integer, primary_key=True, index=True)
    referrer_id = Column(Integer, ForeignKey("user.id"), nullable=True, index=True)  # 转介绍推荐人（可为空）
    name = Column(String(32), nullable=False)
    gender = Column(String(8), nullable=False)   # 男 / 女
    age = Column(Integer, nullable=False)
    city = Column(String(32), nullable=False)
    join_time = Column(Date, nullable=False)    # 入会时间
    member_level = Column(String(32), nullable=True)  # 会员等级 level_key（如 bronze/silver/gold/diamond）
    level_updated_at = Column(DateTime, nullable=True)
    balance = Column(Float, default=0.0)  # 储值余额（元）
    card_quota = Column(Integer, default=0)  # 卡项剩余次数
    points = Column(Integer, default=0)  # 积分余额（或累计）
    is_wecom_friend = Column(Boolean, default=False)
    is_employee = Column(Boolean, default=False)
    is_reseller = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    transactions = relationship("Transaction", back_populates="user", order_by="Transaction.created_at.desc()")
    wecom = relationship("WecomStats", back_populates="user", uselist=False)
    segment_assign = relationship("UserSegment", back_populates="user", uselist=False)
    rfm = relationship("RfmScore", back_populates="user", uselist=False)


class Transaction(Base):
    """交易记录（单次到店消费）"""
    __tablename__ = "transaction"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id"), nullable=False, index=True)
    store_id = Column(Integer, ForeignKey("store.id"), nullable=False, index=True)
    therapist_id = Column(Integer, ForeignKey("therapist.id"), nullable=True, index=True)
    rating = Column(Integer, nullable=True)  # 1-5
    payment_method = Column(String(16), nullable=True)  # 微信/支付宝/储值/卡项/混合
    is_stored_value = Column(Boolean, default=False)  # 是否使用储值
    coupon_used = Column(Boolean, default=False)  # 是否使用优惠券
    amount = Column(Float, nullable=False)      # 消费金额（元）
    created_at = Column(DateTime, nullable=False)

    user = relationship("User", back_populates="transactions")
    store = relationship("Store", back_populates="transactions")
    therapist = relationship("Therapist", back_populates="transactions")


class WecomStats(Base):
    """企微互动数据（可选首期简化）"""
    __tablename__ = "wecom_stats"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id"), nullable=False, unique=True, index=True)
    engagement_rate = Column(Float, default=0.0)   # 互动率 0-1
    conversion_rate = Column(Float, default=0.0)   # 转化率 0-1
    social_score = Column(Float, default=0.0)     # 社交得分 0-100
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="wecom")


class SegmentDefinition(Base):
    """用户分类定义（核心/潜力/低价值及子类）"""
    __tablename__ = "segment_definition"

    id = Column(Integer, primary_key=True, index=True)
    segment_type = Column(String(32), nullable=False)   # core / potential / low_value
    subtype = Column(String(64), nullable=False)        # 至尊VIP、高客单低频 等
    name_cn = Column(String(64), nullable=False)
    description = Column(Text)
    features = Column(Text)                            # 特征描述
    strategy = Column(Text)                            # 运营策略
    sort_order = Column(Integer, default=0)


class UserSegment(Base):
    """用户与分类关联"""
    __tablename__ = "user_segment"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id"), nullable=False, unique=True, index=True)
    segment_type = Column(String(32), nullable=False)
    subtype = Column(String(64), nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="segment_assign")


class RfmScore(Base):
    """RFM 得分（R 30% + F 30% + M 40%）"""
    __tablename__ = "rfm_score"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id"), nullable=False, unique=True, index=True)
    recency_days = Column(Integer, nullable=False)    # 最近一次消费距今天数
    frequency = Column(Integer, nullable=False)        # 近365天消费频次
    monetary = Column(Float, nullable=False)          # 近365天消费金额
    r_score = Column(Integer, nullable=False)         # 1-5
    f_score = Column(Integer, nullable=False)
    m_score = Column(Integer, nullable=False)
    rfm_type = Column(String(32), nullable=False)     # 重要价值/潜力/流失 等
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="rfm")


class MemberLevelDefinition(Base):
    """会员等级定义"""
    __tablename__ = "member_level_definition"

    id = Column(Integer, primary_key=True, index=True)
    level_key = Column(String(32), nullable=False, unique=True, index=True)  # bronze/silver/gold/diamond
    name_cn = Column(String(32), nullable=False)  # 铜牌/银牌/金牌/钻石
    min_consumption = Column(Float, default=0.0)  # 近365天累计消费门槛
    min_frequency = Column(Integer, default=0)  # 近365天到店次数门槛
    sort_order = Column(Integer, default=0)


class Therapist(Base):
    """技师主数据"""
    __tablename__ = "therapist"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(32), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    transactions = relationship("Transaction", back_populates="therapist")


class Appointment(Base):
    """预约记录"""
    __tablename__ = "appointment"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id"), nullable=False, index=True)
    store_id = Column(Integer, ForeignKey("store.id"), nullable=False, index=True)
    channel = Column(String(16), nullable=False)  # 微信/小程序/电话/到店
    scheduled_at = Column(DateTime, nullable=False)
    cancelled = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
