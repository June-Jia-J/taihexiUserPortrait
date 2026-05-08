# Seed 脚本 - 为仪表盘、帕累托、RFM、用户分类、画像详情准备数据
# 修订: v1 | jiajing(jiajing@163.com)

import logging
import random
from datetime import datetime, date, timedelta
from pathlib import Path

# 固定随机种子，便于复现
random.seed(42)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def run_seed():
    from app.database import init_db, SessionLocal
    from app.models import (
        Store, User, Transaction, WecomStats,
        SegmentDefinition, UserSegment, RfmScore, MemberLevelDefinition,
        Therapist, Appointment,
    )

    # 创建表
    init_db()
    db = SessionLocal()

    try:
        if db.query(Store).first() is not None:
            logger.info("检测到已有数据，执行增量回填（不会清空原数据）")
            _backfill_extensions(db)
            logger.info("增量回填完成")
            return

        # 1. 门店
        stores = [
            Store(name="泰合玺南京新街口店", city="南京市"),
            Store(name="泰合玺南京河西店", city="南京市"),
            Store(name="泰合玺苏州观前店", city="苏州市"),
            Store(name="泰合玺苏州园区店", city="苏州市"),
            Store(name="泰合玺上海静安店", city="上海市"),
            Store(name="泰合玺上海徐汇店", city="上海市"),
            Store(name="泰合玺杭州西湖店", city="杭州市"),
            Store(name="泰合玺杭州滨江店", city="杭州市"),
        ]
        for s in stores:
            db.add(s)
        db.commit()
        logger.info("已插入 %d 家门店", len(stores))

        # 2. 用户分类定义
        segment_defs = [
            SegmentDefinition(segment_type="core", subtype="至尊VIP", name_cn="至尊VIP",
                description="累计消费 Top5%，客单价超1000元，年消费≥10次",
                features="高消费、高频次、高客单", strategy="专属顾问、优先预约、生日礼遇", sort_order=1),
            SegmentDefinition(segment_type="core", subtype="高频忠诚客", name_cn="高频忠诚客",
                description="年消费≥8次，复购周期≤30天，固定项目偏好",
                features="复购稳定、项目偏好明确", strategy="固定技师、会员日权益", sort_order=2),
            SegmentDefinition(segment_type="core", subtype="企微KOC", name_cn="企微KOC",
                description="企微互动 Top5%，转介绍≥5人，社群活跃度高",
                features="高互动、高转介绍", strategy="KOC 激励、专属活动", sort_order=3),
            SegmentDefinition(segment_type="potential", subtype="高客单低频", name_cn="高客单低频",
                description="客单价≥800元，年消费2-3次",
                features="单次消费高但频次低", strategy="唤醒到店、套餐推荐", sort_order=10),
            SegmentDefinition(segment_type="potential", subtype="企微活跃未转化", name_cn="企微活跃未转化",
                description="企微互动率≥30%，3个月未到店",
                features="线上活跃、线下沉默", strategy="到店券、限时体验", sort_order=11),
            SegmentDefinition(segment_type="potential", subtype="新客高潜力", name_cn="新客高潜力",
                description="首单消费≥500元，满意度评分≥4.8",
                features="首单质量高", strategy="二次到店礼、储值引导", sort_order=12),
            SegmentDefinition(segment_type="low_value", subtype="低频低客单", name_cn="低频低客单",
                description="年消费≤1次，客单价＜300元",
                features="低频、低客单", strategy="常规触达、不重点投入", sort_order=20),
            SegmentDefinition(segment_type="low_value", subtype="流失风险高", name_cn="流失风险高",
                description="6个月未到店，消费下降≥50%",
                features="长期未到店", strategy="流失召回、大额优惠", sort_order=21),
            SegmentDefinition(segment_type="low_value", subtype="企微沉默", name_cn="企微沉默",
                description="企微互动率＜5%，无转化记录",
                features="企微不互动", strategy="内容触达、不强推", sort_order=22),
        ]
        for d in segment_defs:
            db.add(d)
        db.commit()
        logger.info("已插入 %d 条分类定义", len(segment_defs))

        # 2.1 会员等级定义（基于近365天消费金额+频次门槛）
        levels = [
            MemberLevelDefinition(level_key="bronze", name_cn="铜牌", min_consumption=0, min_frequency=0, sort_order=1),
            MemberLevelDefinition(level_key="silver", name_cn="银牌", min_consumption=5000, min_frequency=3, sort_order=2),
            MemberLevelDefinition(level_key="gold", name_cn="金牌", min_consumption=20000, min_frequency=8, sort_order=3),
            MemberLevelDefinition(level_key="diamond", name_cn="钻石", min_consumption=50000, min_frequency=15, sort_order=4),
        ]
        for lv in levels:
            db.add(lv)
        db.commit()
        logger.info("已插入 %d 条会员等级定义", len(levels))

        # 3. 用户：2000 人，全部为普通消费者
        cities = ["南京市", "苏州市", "上海市", "杭州市"]
        join_end = date.today()
        join_start = join_end - timedelta(days=24 * 30)
        users = []
        for i in range(2000):
            gender = "男" if random.random() < 0.45 else "女"
            name = "用户" + str(i + 1).zfill(4)
            age = random.randint(22, 52)
            city = random.choice(cities)
            join_days = random.randint(0, 24 * 30)
            join_time = join_end - timedelta(days=join_days)
            is_wecom = random.random() < 0.27
            u = User(
                name=name, gender=gender, age=age, city=city,
                join_time=join_time, is_wecom_friend=is_wecom,
                is_employee=False, is_reseller=False,
            )
            db.add(u)
            users.append(u)
        db.commit()
        for u in users:
            db.refresh(u)
        user_ids = [u.id for u in users]
        wecom_count = sum(1 for u in users if u.is_wecom_friend)
        logger.info("已插入 %d 个用户，企微好友 %d (%.1f%%)", len(users), wecom_count, wecom_count / len(users) * 100)

        # 3.1 转介绍关系：约 15% 用户有推荐人 referrer_id
        # 注意：推荐人不能是本人；为保证推荐人存在，候选推荐人从全量用户中随机抽取即可
        referral_ratio = 0.15
        referral_cnt = int(len(users) * referral_ratio)
        referred_users = random.sample(users, referral_cnt) if referral_cnt > 0 else []
        for u in referred_users:
            # 避免自引用
            ref = random.choice(users)
            while ref.id == u.id:
                ref = random.choice(users)
            u.referrer_id = ref.id
        db.commit()
        logger.info("已生成 %d 条转介绍关系(referrer_id)", len(referred_users))

        # 4. 交易：帕累托分布
        random.shuffle(user_ids)
        n_core, n_potential = 400, 600
        core_ids = set(user_ids[:n_core])
        potential_ids = set(user_ids[n_core : n_core + n_potential])
        low_ids = set(user_ids[n_core + n_potential :])
        store_ids = [s.id for s in stores]
        today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        start_date = today - timedelta(days=365)
        tx_count = 0
        for uid in user_ids:
            if uid in core_ids:
                num_orders = random.randint(12, 35)
                amount_range = (800, 2200)
            elif uid in potential_ids:
                num_orders = random.randint(3, 10)
                amount_range = (400, 1200)
            else:
                num_orders = random.randint(0, 3)
                amount_range = (100, 450)
            for _ in range(num_orders):
                day_offset = random.randint(0, 364)
                created_at = start_date + timedelta(days=day_offset, hours=random.randint(10, 20), minutes=random.randint(0, 59))
                amount = round(random.uniform(*amount_range), 2)
                db.add(Transaction(user_id=uid, store_id=random.choice(store_ids), amount=amount, created_at=created_at))
                tx_count += 1
        db.commit()
        logger.info("已插入 %d 条交易记录", tx_count)

        # 4.1 技师主数据
        therapist_names = ["李娜", "王芳", "张敏", "陈静", "刘婷", "周倩", "杨雪", "赵丽", "孙燕", "胡颖", "朱琳", "何洁"]
        therapists = []
        for n in therapist_names:
            t = Therapist(name=f"技师{n}")
            db.add(t)
            therapists.append(t)
        db.commit()
        for t in therapists:
            db.refresh(t)
        therapist_ids = [t.id for t in therapists]
        logger.info("已插入 %d 名技师", len(therapists))

        # 4.2 支付偏好与技师偏好：为交易写入 payment_method / coupon_used / therapist_id / rating
        pay_methods = ["微信", "支付宝", "储值", "卡项", "混合"]
        txs = db.query(Transaction).all()
        for tx in txs:
            pm = random.choices(pay_methods, weights=[0.45, 0.25, 0.15, 0.10, 0.05], k=1)[0]
            tx.payment_method = pm
            tx.is_stored_value = pm in ("储值", "混合") and random.random() < 0.7
            tx.coupon_used = random.random() < (0.28 if pm in ("微信", "支付宝") else 0.18)
            # 技师：约 75% 交易有技师
            if random.random() < 0.75 and therapist_ids:
                tx.therapist_id = random.choice(therapist_ids)
                tx.rating = random.choices([5, 4, 3, 2, 1], weights=[0.55, 0.28, 0.12, 0.04, 0.01], k=1)[0]
        db.commit()
        logger.info("已为 %d 笔交易写入支付与技师字段", len(txs))

        # 4.3 预约数据：约 35% 用户有预约记录，渠道/时段/取消率有分布
        channels = ["微信", "小程序", "电话", "到店"]
        appt_users = random.sample(users, int(len(users) * 0.35))
        appt_count = 0
        for u in appt_users:
            n_appt = random.randint(1, 6)
            for _ in range(n_appt):
                day_offset = random.randint(0, 180)
                hour = random.choices([10, 11, 14, 15, 16, 19, 20], weights=[1, 1, 2, 2, 2, 1.5, 1.5], k=1)[0]
                minute = random.choice([0, 10, 20, 30, 40, 50])
                scheduled_at = today - timedelta(days=day_offset) + timedelta(hours=hour, minutes=minute)
                created_at = scheduled_at - timedelta(days=random.randint(0, 10), hours=random.randint(1, 12))
                channel = random.choices(channels, weights=[0.35, 0.35, 0.18, 0.12], k=1)[0]
                cancelled = random.random() < 0.10
                db.add(
                    Appointment(
                        user_id=u.id,
                        store_id=random.choice(store_ids),
                        channel=channel,
                        scheduled_at=scheduled_at,
                        cancelled=cancelled,
                        created_at=created_at,
                    )
                )
                appt_count += 1
        db.commit()
        logger.info("已插入 %d 条预约记录", appt_count)

        # 5. 企微互动数据
        wecom_users = [u for u in users if u.is_wecom_friend]
        for u in wecom_users:
            db.add(WecomStats(
                user_id=u.id,
                engagement_rate=round(random.uniform(0.05, 0.85), 4),
                conversion_rate=round(random.uniform(0, 0.6), 4),
                social_score=round(random.uniform(0, 95), 1),
            ))
        db.commit()
        logger.info("已插入 %d 条企微互动数据", len(wecom_users))

        # 6. RFM 得分
        cutoff = today - timedelta(days=365)
        for u in users:
            txs = db.query(Transaction).filter(Transaction.user_id == u.id, Transaction.created_at >= cutoff).all()
            if not txs:
                recency_days, frequency, monetary = 999, 0, 0.0
            else:
                last_dt = max(t.created_at for t in txs)
                recency_days = (today - last_dt.replace(tzinfo=None)).days if last_dt else 999
                frequency = len(txs)
                monetary = sum(t.amount for t in txs)
            r_score = 5 if recency_days <= 30 else (4 if recency_days <= 90 else (3 if recency_days <= 180 else (2 if recency_days <= 365 else 1)))
            f_score = min(5, max(1, (frequency // 3) + 1))
            m_score = 5 if monetary >= 8000 else (4 if monetary >= 5000 else (3 if monetary >= 2000 else (2 if monetary >= 500 else 1)))
            if r_score >= 4 and f_score >= 4 and m_score >= 4:
                rfm_type = "重要价值客户"
            elif r_score >= 4 and (f_score <= 2 or m_score <= 2):
                rfm_type = "潜力客户"
            elif r_score <= 2 and (f_score >= 3 or m_score >= 3):
                rfm_type = "流失预警"
            elif r_score <= 2 and f_score <= 2:
                rfm_type = "一般挽留"
            elif r_score >= 3 and f_score >= 3:
                rfm_type = "重要发展"
            else:
                rfm_type = "一般保持"
            db.add(RfmScore(
                user_id=u.id, recency_days=recency_days, frequency=frequency, monetary=round(monetary, 2),
                r_score=r_score, f_score=f_score, m_score=m_score, rfm_type=rfm_type,
            ))
        db.commit()
        logger.info("已计算并插入 %d 条 RFM 得分", len(users))

        # 6.1 会员等级与权益：依据 RFM 的 monetary/frequency 分配等级，并生成权益字段
        # 等级规则：优先满足更高等级门槛；权益字段做随机分布
        def pick_level(monetary: float, frequency: int) -> str:
            if monetary >= 50000 and frequency >= 15:
                return "diamond"
            if monetary >= 20000 and frequency >= 8:
                return "gold"
            if monetary >= 5000 and frequency >= 3:
                return "silver"
            return "bronze"

        rfm_rows = db.query(RfmScore.user_id, RfmScore.monetary, RfmScore.frequency).all()
        rfm_map = {uid: (float(m or 0), int(f or 0)) for uid, m, f in rfm_rows}
        for u in users:
            m, f = rfm_map.get(u.id, (0.0, 0))
            u.member_level = pick_level(m, f)
            u.level_updated_at = today - timedelta(days=random.randint(0, 180))
            # 权益：更高等级更可能有储值/卡项/积分
            if u.member_level in ("gold", "diamond") and random.random() < 0.65:
                u.balance = round(random.uniform(200, 8000), 2)
            elif u.member_level == "silver" and random.random() < 0.35:
                u.balance = round(random.uniform(0, 3000), 2)
            else:
                u.balance = round(random.uniform(0, 800), 2) if random.random() < 0.15 else 0.0

            if u.member_level in ("gold", "diamond") and random.random() < 0.55:
                u.card_quota = random.randint(1, 20)
            elif u.member_level == "silver" and random.random() < 0.25:
                u.card_quota = random.randint(0, 12)
            else:
                u.card_quota = random.randint(0, 5) if random.random() < 0.12 else 0

            base_points = 0
            if u.member_level == "diamond":
                base_points = random.randint(2000, 20000)
            elif u.member_level == "gold":
                base_points = random.randint(1000, 12000)
            elif u.member_level == "silver":
                base_points = random.randint(0, 6000)
            else:
                base_points = random.randint(0, 1500)
            u.points = base_points if random.random() < 0.7 else int(base_points * random.uniform(0, 0.4))
        db.commit()
        logger.info("已为用户写入会员等级与权益字段")

        # 7. 用户分类关联
        for u in users:
            if u.id in core_ids:
                sub = random.choice(["至尊VIP", "高频忠诚客", "企微KOC"])
                seg_type = "core"
            elif u.id in potential_ids:
                sub = random.choice(["高客单低频", "企微活跃未转化", "新客高潜力"])
                seg_type = "potential"
            else:
                sub = random.choice(["低频低客单", "流失风险高", "企微沉默"])
                seg_type = "low_value"
            db.add(UserSegment(user_id=u.id, segment_type=seg_type, subtype=sub))
        db.commit()
        logger.info("已关联用户分类")

        logger.info("Seed 完成")
    finally:
        db.close()


def _backfill_extensions(db):
    """
    当数据库已存在（store 已插入）时，为新增功能做“增量回填”，避免因为旧库缺字段/缺数据导致新接口 500。
    依赖：init_db() 已运行（会 create_all + sqlite 轻量迁移补列）。
    """
    from datetime import datetime, timedelta
    from sqlalchemy import func

    from app.models import (
        Store, User, Transaction, WecomStats,
        SegmentDefinition, UserSegment, RfmScore, MemberLevelDefinition,
        Therapist, Appointment,
    )
    import random
    if db.query(MemberLevelDefinition).first() is None:
        levels = [
            MemberLevelDefinition(level_key="bronze", name_cn="铜牌", min_consumption=0, min_frequency=0, sort_order=1),
            MemberLevelDefinition(level_key="silver", name_cn="银牌", min_consumption=5000, min_frequency=3, sort_order=2),
            MemberLevelDefinition(level_key="gold", name_cn="金牌", min_consumption=20000, min_frequency=8, sort_order=3),
            MemberLevelDefinition(level_key="diamond", name_cn="钻石", min_consumption=50000, min_frequency=15, sort_order=4),
        ]
        for lv in levels:
            db.add(lv)
        db.commit()
        logger.info("回填：会员等级定义已补齐")

    # 2) referrer_id：若全为空则生成约 15%
    total_users = db.query(func.count(User.id)).scalar() or 0
    if total_users:
        referred_cnt = db.query(func.count(User.id)).filter(User.referrer_id.isnot(None)).scalar() or 0
        if referred_cnt == 0:
            users = db.query(User.id).all()
            user_ids = [u[0] for u in users]
            sample_cnt = int(total_users * 0.15)
            target_ids = random.sample(user_ids, sample_cnt) if sample_cnt > 0 else []
            for uid in target_ids:
                ref = random.choice(user_ids)
                while ref == uid:
                    ref = random.choice(user_ids)
                db.query(User).filter(User.id == uid).update({"referrer_id": ref})
            db.commit()
            logger.info("回填：referrer_id 已生成 %d 条", len(target_ids))

    # 3) member_level/权益：若 member_level 大量为空则基于 rfm_score 回填
    null_level_cnt = db.query(func.count(User.id)).filter(User.member_level.is_(None)).scalar() or 0
    if null_level_cnt > 0:
        now = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)

        def pick_level(monetary: float, frequency: int) -> str:
            if monetary >= 50000 and frequency >= 15:
                return "diamond"
            if monetary >= 20000 and frequency >= 8:
                return "gold"
            if monetary >= 5000 and frequency >= 3:
                return "silver"
            return "bronze"

        rfm_rows = db.query(RfmScore.user_id, RfmScore.monetary, RfmScore.frequency).all()
        rfm_map = {uid: (float(m or 0), int(f or 0)) for uid, m, f in rfm_rows}
        users = db.query(User).all()
        for u in users:
            if u.member_level:
                continue
            m, f = rfm_map.get(u.id, (0.0, 0))
            u.member_level = pick_level(m, f)
            u.level_updated_at = now - timedelta(days=random.randint(0, 180))
            # 权益字段（简单补齐）
            if u.balance is None:
                u.balance = 0.0
            if u.card_quota is None:
                u.card_quota = 0
            if u.points is None:
                u.points = 0
        db.commit()
        logger.info("回填：member_level/level_updated_at 已补齐（并兜底权益字段）")

    # 4) 技师主数据
    if db.query(Therapist).first() is None:
        therapist_names = ["李娜", "王芳", "张敏", "陈静", "刘婷", "周倩", "杨雪", "赵丽", "孙燕", "胡颖", "朱琳", "何洁"]
        for n in therapist_names:
            db.add(Therapist(name=f"技师{n}"))
        db.commit()
        logger.info("回填：技师主数据已补齐")

    # 5) 为历史交易补齐支付/技师字段（仅对缺失字段的交易）
    pay_methods = ["微信", "支付宝", "储值", "卡项", "混合"]
    therapist_ids = [t[0] for t in db.query(Therapist.id).all()]
    txs = db.query(Transaction).filter(
        (Transaction.payment_method.is_(None)) | (Transaction.therapist_id.is_(None))
    ).all()
    if txs:
        for tx in txs:
            if tx.payment_method is None:
                pm = random.choices(pay_methods, weights=[0.45, 0.25, 0.15, 0.10, 0.05], k=1)[0]
                tx.payment_method = pm
                tx.is_stored_value = pm in ("储值", "混合") and random.random() < 0.7
                tx.coupon_used = random.random() < (0.28 if pm in ("微信", "支付宝") else 0.18)
            if tx.therapist_id is None and therapist_ids and random.random() < 0.75:
                tx.therapist_id = random.choice(therapist_ids)
                tx.rating = random.choices([5, 4, 3, 2, 1], weights=[0.55, 0.28, 0.12, 0.04, 0.01], k=1)[0]
        db.commit()
        logger.info("回填：交易支付/技师字段已补齐 %d 笔（仅缺失项）", len(txs))

    # 6) 预约：若为空则生成一批
    if db.query(Appointment).first() is None:
        store_ids = [s[0] for s in db.query(Store.id).all()]
        users = db.query(User.id).all()
        user_ids = [u[0] for u in users]
        if store_ids and user_ids:
            now = datetime.utcnow().replace(minute=0, second=0, microsecond=0)
            channels = ["微信", "小程序", "电话", "到店"]
            appt_users = random.sample(user_ids, int(len(user_ids) * 0.35))
            appt_count = 0
            for uid in appt_users:
                n_appt = random.randint(1, 6)
                for _ in range(n_appt):
                    day_offset = random.randint(0, 180)
                    hour = random.choices([10, 11, 14, 15, 16, 19, 20], weights=[1, 1, 2, 2, 2, 1.5, 1.5], k=1)[0]
                    minute = random.choice([0, 10, 20, 30, 40, 50])
                    scheduled_at = now - timedelta(days=day_offset) + timedelta(hours=hour, minutes=minute)
                    created_at = scheduled_at - timedelta(days=random.randint(0, 10), hours=random.randint(1, 12))
                    channel = random.choices(channels, weights=[0.35, 0.35, 0.18, 0.12], k=1)[0]
                    cancelled = random.random() < 0.10
                    db.add(
                        Appointment(
                            user_id=uid,
                            store_id=random.choice(store_ids),
                            channel=channel,
                            scheduled_at=scheduled_at,
                            cancelled=cancelled,
                            created_at=created_at,
                        )
                    )
                    appt_count += 1
            db.commit()
            logger.info("回填：预约记录已生成 %d 条", appt_count)


if __name__ == "__main__":
    run_seed()
