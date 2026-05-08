import { useState, useEffect } from "react";
import { Card, Row, Col, Spin, Statistic, Table } from "antd";
import ReactECharts from "echarts-for-react";
import { api } from "../api/client";
import { chartBase, chartColors } from "../styles/charts";

interface WecomSummary {
  wecom_total: number;
  high_value_count: number;
  high_value_pct: number;
}

interface ValueTier {
  tier_key: string;
  tier_name: string;
  user_count: number;
  user_pct: number;
  avg_engagement_rate: number;
  avg_conversion_rate: number;
  avg_social_score: number;
}

export default function WecomValue() {
  const [summary, setSummary] = useState<WecomSummary | null>(null);
  const [tiers, setTiers] = useState<ValueTier[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get<WecomSummary>("/api/wecom/summary"),
      api.get<{ tiers: ValueTier[] }>("/api/wecom/value-tiers"),
    ])
      .then(([r1, r2]) => {
        setSummary(r1.data);
        setTiers(r2.data.tiers || []);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="page-loading">
        <Spin size="large" />
      </div>
    );
  }

  const pieOption =
    tiers.length > 0
      ? {
          ...chartBase,
          title: { text: "企微好友价值分层", left: "center", textStyle: { fontSize: 14, color: "#1a2332" } },
          tooltip: { trigger: "item" },
          color: chartColors,
          series: [
            {
              type: "pie",
              radius: ["42%", "68%"],
              center: ["50%", "55%"],
              data: tiers.map((t) => ({ name: t.tier_name, value: t.user_count })),
              emphasis: { itemStyle: { shadowBlur: 10 } },
            },
          ],
        }
      : null;

  const columns = [
    { title: "分层", dataIndex: "tier_name", key: "tier_name" },
    { title: "人数", dataIndex: "user_count", key: "user_count" },
    { title: "占比%", dataIndex: "user_pct", key: "user_pct" },
    { title: "平均互动率", dataIndex: "avg_engagement_rate", key: "avg_engagement_rate", render: (v: number) => (v != null ? (v * 100).toFixed(2) + "%" : "-") },
    { title: "平均转化率", dataIndex: "avg_conversion_rate", key: "avg_conversion_rate", render: (v: number) => (v != null ? (v * 100).toFixed(2) + "%" : "-") },
    { title: "平均社交分", dataIndex: "avg_social_score", key: "avg_social_score", render: (v: number) => v?.toFixed(1) ?? "-" },
  ];

  return (
    <>
      <h1 className="page-title">企微价值分层</h1>
      {summary && (
        <section aria-label="企微概览">
          <Row gutter={[16, 16]} style={{ marginBottom: "var(--spacing-section)" }}>
            <Col xs={24} sm={8}>
              <Card className="stat-card">
                <Statistic title="企微好友总数" value={summary.wecom_total} />
              </Card>
            </Col>
            <Col xs={24} sm={8}>
              <Card className="stat-card">
                <Statistic title="高价值用户数" value={summary.high_value_count} />
              </Card>
            </Col>
            <Col xs={24} sm={8}>
              <Card className="stat-card">
                <Statistic title="高价值占比" value={summary.high_value_pct} suffix="%" />
              </Card>
            </Col>
          </Row>
        </section>
      )}
      {pieOption && (
        <section aria-label="分层分布" style={{ marginBottom: "var(--spacing-section)" }}>
          <Card className="app-card">
            <div className="chart-responsive" style={{ height: 320 }}>
              <ReactECharts option={pieOption} style={{ height: "100%", width: "100%" }} />
            </div>
          </Card>
        </section>
      )}
      <section aria-label="分层数据">
        <Card className="app-card" title="分层明细">
          <Table rowKey="tier_key" dataSource={tiers} columns={columns} pagination={false} scroll={{ x: 520 }} />
        </Card>
      </section>
    </>
  );
}
