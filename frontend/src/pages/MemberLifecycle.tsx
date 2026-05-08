import { useEffect, useMemo, useState } from "react";
import { Card, Col, Row, Spin, Statistic, Table } from "antd";
import ReactECharts from "echarts-for-react";
import { api } from "../api/client";
import { chartBase, chartColors } from "../styles/charts";
import { useIsMobile } from "../hooks/useWindowSize";

interface LevelDistRow {
  level_key: string;
  name_cn: string;
  user_count: number;
  user_pct: number;
}

interface LevelDistResp {
  distribution: LevelDistRow[];
}

interface ChurnBucketRow {
  bucket: string;
  user_count: number;
}

interface ChurnRiskResp {
  distribution: ChurnBucketRow[];
  high_risk_count: number;
  high_risk_pct: number;
}

interface DowngradeUser {
  user_id: number;
  name: string;
  member_level: string | null;
  reason: string;
}

interface DowngradeResp {
  user_count: number;
  user_pct: number;
  users: DowngradeUser[];
}

interface UpgradeRow {
  level_key: string;
  name_cn: string;
  avg_days_since_join: number;
  user_count: number;
}

interface UpgradeResp {
  levels: UpgradeRow[];
}

interface BenefitPointsDist {
  bucket: string;
  user_count: number;
}

interface BenefitResp {
  total_users: number;
  balance_user_count: number;
  balance_user_pct: number;
  card_user_count: number;
  card_user_pct: number;
  points_user_count: number;
  points_user_pct: number;
  points_distribution: BenefitPointsDist[];
}

export default function MemberLifecycle() {
  const isMobile = useIsMobile();
  const [loading, setLoading] = useState(true);
  const [levelDist, setLevelDist] = useState<LevelDistRow[]>([]);
  const [churn, setChurn] = useState<ChurnRiskResp | null>(null);
  const [downgrade, setDowngrade] = useState<DowngradeResp | null>(null);
  const [upgrade, setUpgrade] = useState<UpgradeResp | null>(null);
  const [benefit, setBenefit] = useState<BenefitResp | null>(null);

  useEffect(() => {
    Promise.all([
      api.get<LevelDistResp>("/api/member-lifecycle/level-distribution"),
      api.get<ChurnRiskResp>("/api/member-lifecycle/churn-risk"),
      api.get<DowngradeResp>("/api/member-lifecycle/downgrade-risk?limit=50"),
      api.get<UpgradeResp>("/api/member-lifecycle/upgrade-speed"),
      api.get<BenefitResp>("/api/member-lifecycle/benefit-usage"),
    ])
      .then(([r1, r2, r3, r4, r5]) => {
        setLevelDist(r1.data.distribution || []);
        setChurn(r2.data);
        setDowngrade(r3.data);
        setUpgrade(r4.data);
        setBenefit(r5.data);
      })
      .finally(() => setLoading(false));
  }, []);

  const levelPieOption = useMemo(() => {
    if (!levelDist.length) return null;
    return {
      ...chartBase,
      title: { text: "会员等级分布", left: "center", textStyle: { fontSize: 14, color: "#1a2332" } },
      tooltip: { trigger: "item" },
      color: chartColors,
      series: [
        {
          type: "pie",
          radius: ["42%", "68%"],
          center: ["50%", "55%"],
          data: levelDist.map((d) => ({ name: d.name_cn, value: d.user_count })),
          emphasis: { itemStyle: { shadowBlur: 10 } },
        },
      ],
    };
  }, [levelDist]);

  const churnBarOption = useMemo(() => {
    if (!churn?.distribution?.length) return null;
    return {
      ...chartBase,
      title: { text: "流失风险分布（最近一次消费）", left: "center", textStyle: { fontSize: 14, color: "#1a2332" } },
      tooltip: { trigger: "axis" },
      color: [chartColors[0]],
      xAxis: { type: "category", data: churn.distribution.map((d) => d.bucket), axisLabel: { rotate: isMobile ? 30 : 0 } },
      yAxis: { type: "value", splitLine: { lineStyle: { color: "#e8eef4", type: "dashed" } } },
      series: [{ type: "bar", name: "用户数", data: churn.distribution.map((d) => d.user_count) }],
    };
  }, [churn, isMobile]);

  const pointsOption = useMemo(() => {
    if (!benefit?.points_distribution?.length) return null;
    return {
      ...chartBase,
      title: { text: "积分分布", left: "center", textStyle: { fontSize: 14, color: "#1a2332" } },
      tooltip: { trigger: "axis" },
      color: [chartColors[5]],
      xAxis: { type: "category", data: benefit.points_distribution.map((d) => d.bucket), axisLabel: { rotate: isMobile ? 30 : 0 } },
      yAxis: { type: "value", splitLine: { lineStyle: { color: "#e8eef4", type: "dashed" } } },
      series: [{ type: "bar", name: "用户数", data: benefit.points_distribution.map((d) => d.user_count) }],
    };
  }, [benefit, isMobile]);

  if (loading) {
    return (
      <div className="page-loading">
        <Spin size="large" />
      </div>
    );
  }

  const downgradeColumns = [
    { title: "用户", dataIndex: "name", key: "name" },
    { title: "等级Key", dataIndex: "member_level", key: "member_level", width: 120 },
    { title: "原因", dataIndex: "reason", key: "reason" },
  ];

  const upgradeColumns = [
    { title: "等级", dataIndex: "name_cn", key: "name_cn" },
    { title: "用户数", dataIndex: "user_count", key: "user_count" },
    { title: "平均在会时长(天)", dataIndex: "avg_days_since_join", key: "avg_days_since_join" },
  ];

  return (
    <>
      <h1 className="page-title">会员生命周期</h1>

      <section aria-label="会员等级与流失风险" style={{ marginBottom: "var(--spacing-section)" }}>
        <Row gutter={[16, 16]}>
          {levelPieOption && (
            <Col xs={24} md={12}>
              <Card className="app-card">
                <div className="chart-responsive" style={{ height: 320 }}>
                  <ReactECharts option={levelPieOption} style={{ height: "100%", width: "100%" }} />
                </div>
              </Card>
            </Col>
          )}
          <Col xs={24} md={12}>
            <Row gutter={[16, 16]}>
              {churn && (
                <>
                  <Col xs={24} sm={12}>
                    <Card className="stat-card">
                      <Statistic title="高流失风险人数(>180天)" value={churn.high_risk_count} />
                    </Card>
                  </Col>
                  <Col xs={24} sm={12}>
                    <Card className="stat-card">
                      <Statistic title="高流失风险占比" value={churn.high_risk_pct} suffix="%" />
                    </Card>
                  </Col>
                </>
              )}
              {benefit && (
                <>
                  <Col xs={24} sm={12}>
                    <Card className="stat-card">
                      <Statistic title="有储值用户占比" value={benefit.balance_user_pct} suffix="%" />
                      <div style={{ fontSize: 12, color: "var(--text-secondary)", marginTop: 4 }}>共 {benefit.balance_user_count} 人</div>
                    </Card>
                  </Col>
                  <Col xs={24} sm={12}>
                    <Card className="stat-card">
                      <Statistic title="有卡项用户占比" value={benefit.card_user_pct} suffix="%" />
                      <div style={{ fontSize: 12, color: "var(--text-secondary)", marginTop: 4 }}>共 {benefit.card_user_count} 人</div>
                    </Card>
                  </Col>
                </>
              )}
            </Row>
          </Col>
        </Row>
      </section>

      {churnBarOption && (
        <section aria-label="流失风险分布" style={{ marginBottom: "var(--spacing-section)" }}>
          <Card className="app-card">
            <div className="chart-responsive" style={{ height: 320 }}>
              <ReactECharts option={churnBarOption} style={{ height: "100%", width: "100%" }} />
            </div>
          </Card>
        </section>
      )}

      {(upgrade?.levels?.length ?? 0) > 0 && (
        <section aria-label="升级速度" style={{ marginBottom: "var(--spacing-section)" }}>
          <Card className="app-card" title="升级速度（简化口径：平均在会时长）">
            <Table rowKey="level_key" dataSource={upgrade?.levels || []} columns={upgradeColumns} pagination={false} scroll={{ x: 420 }} />
          </Card>
        </section>
      )}

      {benefit && pointsOption && (
        <section aria-label="权益使用" style={{ marginBottom: "var(--spacing-section)" }}>
          <Card className="app-card" title="权益使用（简化字段：储值/卡项/积分）">
            <Row gutter={[16, 16]}>
              <Col xs={24} sm={8}>
                <Card className="stat-card">
                  <Statistic title="有积分用户占比" value={benefit.points_user_pct} suffix="%" />
                  <div style={{ fontSize: 12, color: "var(--text-secondary)", marginTop: 4 }}>共 {benefit.points_user_count} 人</div>
                </Card>
              </Col>
              <Col xs={24} sm={16}>
                <div className="chart-responsive" style={{ height: 300 }}>
                  <ReactECharts option={pointsOption} style={{ height: "100%", width: "100%" }} />
                </div>
              </Col>
            </Row>
          </Card>
        </section>
      )}

      {downgrade && (
        <section aria-label="降级风险">
          <Card className="app-card" title="降级风险">
            <Row gutter={[16, 16]} style={{ marginBottom: 12 }}>
              <Col xs={24} sm={12} md={6}>
                <Card className="stat-card">
                  <Statistic title="降级风险人数" value={downgrade.user_count} />
                </Card>
              </Col>
              <Col xs={24} sm={12} md={6}>
                <Card className="stat-card">
                  <Statistic title="降级风险占比" value={downgrade.user_pct} suffix="%" />
                </Card>
              </Col>
            </Row>
            <Table rowKey="user_id" dataSource={downgrade.users || []} columns={downgradeColumns} pagination={false} scroll={{ x: 520 }} />
          </Card>
        </section>
      )}
    </>
  );
}

