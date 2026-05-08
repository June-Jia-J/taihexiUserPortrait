import { useEffect, useMemo, useState } from "react";
import { Card, Col, Row, Spin, Statistic, Table, Tabs } from "antd";
import ReactECharts from "echarts-for-react";
import { api } from "../api/client";
import { chartBase, chartMobileGridWithRotatedLabel, chartColors } from "../styles/charts";
import { useIsMobile } from "../hooks/useWindowSize";

interface SummaryResp {
  revenue_top20_pct_user_count: number;
  profit_top20_pct_user_count: number;
  growth_top20_pct_user_count: number;
  referral_top_count: number;
}

interface RevenueRow {
  group_name: string;
  user_count: number;
  revenue: number;
  revenue_pct: number;
  cumulative_pct: number;
}

interface ProfitRow {
  group_name: string;
  user_count: number;
  profit: number;
  profit_pct: number;
  cumulative_pct: number;
}

interface GrowthRow {
  group_name: string;
  user_count: number;
  growth_amount: number;
  growth_amount_pct: number;
  cumulative_pct: number;
}

interface ReferralRow {
  user_id: number;
  referrer_name: string;
  referral_count: number;
  referral_revenue: number;
}

export default function Contribution() {
  const isMobile = useIsMobile();
  const [loading, setLoading] = useState(true);
  const [summary, setSummary] = useState<SummaryResp | null>(null);
  const [revenue, setRevenue] = useState<RevenueRow[]>([]);
  const [profit, setProfit] = useState<ProfitRow[]>([]);
  const [growth, setGrowth] = useState<GrowthRow[]>([]);
  const [referral, setReferral] = useState<ReferralRow[]>([]);
  const [profitRatio, setProfitRatio] = useState<number | null>(null);
  const [windowDays, setWindowDays] = useState<number | null>(null);

  useEffect(() => {
    Promise.all([
      api.get<SummaryResp>("/api/contribution/summary"),
      api.get<{ data: RevenueRow[] }>("/api/contribution/revenue"),
      api.get<{ data: ProfitRow[]; profit_ratio?: number }>("/api/contribution/profit"),
      api.get<{ data: GrowthRow[]; window_days?: number }>("/api/contribution/growth"),
      api.get<{ top_referrers: ReferralRow[] }>("/api/contribution/referral?top_n=20"),
    ])
      .then(([r0, r1, r2, r3, r4]) => {
        setSummary(r0.data);
        setRevenue(r1.data.data || []);
        setProfit(r2.data.data || []);
        setProfitRatio(typeof r2.data.profit_ratio === "number" ? r2.data.profit_ratio : null);
        setGrowth(r3.data.data || []);
        setWindowDays(typeof r3.data.window_days === "number" ? r3.data.window_days : null);
        setReferral(r4.data.top_referrers || []);
      })
      .finally(() => setLoading(false));
  }, []);

  const baseGrid = isMobile ? chartMobileGridWithRotatedLabel : chartBase;

  const revenueOption = useMemo(() => {
    if (!revenue.length) return null;
    return {
      ...baseGrid,
      tooltip: { trigger: "axis" },
      legend: { data: ["营收(元)", "累计占比"], bottom: isMobile ? 4 : 0 },
      color: [chartColors[0], chartColors[1]],
      xAxis: { type: "category", data: revenue.map((d) => d.group_name), axisLabel: { rotate: isMobile ? 45 : 0, interval: 0 } },
      yAxis: [
        { type: "value", name: "营收(元)", splitLine: { lineStyle: { color: "#e8eef4", type: "dashed" } } },
        { type: "value", name: "累计占比%", max: 100, splitLine: { show: false } },
      ],
      series: [
        { name: "营收(元)", type: "bar", data: revenue.map((d) => d.revenue), barWidth: isMobile ? "38%" : "48%" },
        { name: "累计占比", type: "line", yAxisIndex: 1, smooth: true, data: revenue.map((d) => d.cumulative_pct), symbolSize: isMobile ? 6 : 8 },
      ],
    };
  }, [revenue, baseGrid, isMobile]);

  const profitOption = useMemo(() => {
    if (!profit.length) return null;
    return {
      ...baseGrid,
      tooltip: { trigger: "axis" },
      legend: { data: ["利润(元)", "累计占比"], bottom: isMobile ? 4 : 0 },
      color: [chartColors[2], chartColors[1]],
      xAxis: { type: "category", data: profit.map((d) => d.group_name), axisLabel: { rotate: isMobile ? 45 : 0, interval: 0 } },
      yAxis: [
        { type: "value", name: "利润(元)", splitLine: { lineStyle: { color: "#e8eef4", type: "dashed" } } },
        { type: "value", name: "累计占比%", max: 100, splitLine: { show: false } },
      ],
      series: [
        { name: "利润(元)", type: "bar", data: profit.map((d) => d.profit), barWidth: isMobile ? "38%" : "48%" },
        { name: "累计占比", type: "line", yAxisIndex: 1, smooth: true, data: profit.map((d) => d.cumulative_pct), symbolSize: isMobile ? 6 : 8 },
      ],
    };
  }, [profit, baseGrid, isMobile]);

  const growthOption = useMemo(() => {
    if (!growth.length) return null;
    return {
      ...baseGrid,
      tooltip: { trigger: "axis" },
      legend: { data: ["增长额(元)", "累计占比"], bottom: isMobile ? 4 : 0 },
      color: [chartColors[4], chartColors[1]],
      xAxis: { type: "category", data: growth.map((d) => d.group_name), axisLabel: { rotate: isMobile ? 45 : 0, interval: 0 } },
      yAxis: [
        { type: "value", name: "增长额(元)", splitLine: { lineStyle: { color: "#e8eef4", type: "dashed" } } },
        { type: "value", name: "累计占比%", max: 100, splitLine: { show: false } },
      ],
      series: [
        { name: "增长额(元)", type: "bar", data: growth.map((d) => d.growth_amount), barWidth: isMobile ? "38%" : "48%" },
        { name: "累计占比", type: "line", yAxisIndex: 1, smooth: true, data: growth.map((d) => d.cumulative_pct), symbolSize: isMobile ? 6 : 8 },
      ],
    };
  }, [growth, baseGrid, isMobile]);

  if (loading) {
    return (
      <div className="page-loading">
        <Spin size="large" />
      </div>
    );
  }

  const revenueColumns = [
    { title: "分组", dataIndex: "group_name", key: "group_name" },
    { title: "用户数", dataIndex: "user_count", key: "user_count" },
    { title: "营收(元)", dataIndex: "revenue", key: "revenue", render: (v: number) => v?.toFixed(2) },
    { title: "营收占比%", dataIndex: "revenue_pct", key: "revenue_pct" },
    { title: "累计占比%", dataIndex: "cumulative_pct", key: "cumulative_pct" },
  ];

  const profitColumns = [
    { title: "分组", dataIndex: "group_name", key: "group_name" },
    { title: "用户数", dataIndex: "user_count", key: "user_count" },
    { title: "利润(元)", dataIndex: "profit", key: "profit", render: (v: number) => v?.toFixed(2) },
    { title: "利润占比%", dataIndex: "profit_pct", key: "profit_pct" },
    { title: "累计占比%", dataIndex: "cumulative_pct", key: "cumulative_pct" },
  ];

  const growthColumns = [
    { title: "分组", dataIndex: "group_name", key: "group_name" },
    { title: "用户数", dataIndex: "user_count", key: "user_count" },
    { title: "增长额(元)", dataIndex: "growth_amount", key: "growth_amount", render: (v: number) => v?.toFixed(2) },
    { title: "增长占比%", dataIndex: "growth_amount_pct", key: "growth_amount_pct" },
    { title: "累计占比%", dataIndex: "cumulative_pct", key: "cumulative_pct" },
  ];

  const referralColumns = [
    { title: "推荐人", dataIndex: "referrer_name", key: "referrer_name" },
    { title: "带新人数", dataIndex: "referral_count", key: "referral_count" },
    { title: "新客消费营收(元)", dataIndex: "referral_revenue", key: "referral_revenue", render: (v: number) => v?.toFixed(2) },
  ];

  return (
    <>
      <h1 className="page-title">贡献度分析</h1>
      {summary && (
        <section aria-label="贡献度概览" style={{ marginBottom: "var(--spacing-section)" }}>
          <Row gutter={[16, 16]}>
            <Col xs={24} sm={12} md={6}>
              <Card className="stat-card">
                <Statistic title="营收Top(贡献80%)用户数" value={summary.revenue_top20_pct_user_count} />
              </Card>
            </Col>
            <Col xs={24} sm={12} md={6}>
              <Card className="stat-card">
                <Statistic title="利润Top(贡献80%)用户数" value={summary.profit_top20_pct_user_count} />
                {profitRatio != null && (
                  <div style={{ fontSize: 12, color: "var(--text-secondary)", marginTop: 4 }}>
                    利润=营收×{(profitRatio * 100).toFixed(0)}%
                  </div>
                )}
              </Card>
            </Col>
            <Col xs={24} sm={12} md={6}>
              <Card className="stat-card">
                <Statistic title="增长Top(贡献80%)用户数" value={summary.growth_top20_pct_user_count} />
                {windowDays != null && (
                  <div style={{ fontSize: 12, color: "var(--text-secondary)", marginTop: 4 }}>
                    近{windowDays}天 vs 前{windowDays}天
                  </div>
                )}
              </Card>
            </Col>
            <Col xs={24} sm={12} md={6}>
              <Card className="stat-card">
                <Statistic title="有转介绍的推荐人数" value={summary.referral_top_count} />
              </Card>
            </Col>
          </Row>
        </section>
      )}

      <section aria-label="贡献度明细">
        <Card className="app-card" title="贡献度明细">
          <Tabs
            items={[
              {
                key: "revenue",
                label: "营收贡献",
                children: (
                  <>
                    {revenueOption && (
                      <div className="chart-responsive" style={{ height: isMobile ? 300 : 360, marginBottom: 16 }}>
                        <ReactECharts option={revenueOption} style={{ height: "100%", width: "100%" }} />
                      </div>
                    )}
                    <Table rowKey="group_name" dataSource={revenue} columns={revenueColumns} pagination={false} scroll={{ x: 420 }} />
                  </>
                ),
              },
              {
                key: "profit",
                label: "利润贡献",
                children: (
                  <>
                    {profitOption && (
                      <div className="chart-responsive" style={{ height: isMobile ? 300 : 360, marginBottom: 16 }}>
                        <ReactECharts option={profitOption} style={{ height: "100%", width: "100%" }} />
                      </div>
                    )}
                    <Table rowKey="group_name" dataSource={profit} columns={profitColumns} pagination={false} scroll={{ x: 420 }} />
                  </>
                ),
              },
              {
                key: "growth",
                label: "增长贡献",
                children: (
                  <>
                    {growthOption && (
                      <div className="chart-responsive" style={{ height: isMobile ? 300 : 360, marginBottom: 16 }}>
                        <ReactECharts option={growthOption} style={{ height: "100%", width: "100%" }} />
                      </div>
                    )}
                    <Table rowKey="group_name" dataSource={growth} columns={growthColumns} pagination={false} scroll={{ x: 420 }} />
                  </>
                ),
              },
              {
                key: "referral",
                label: "转介绍贡献",
                children: (
                  <>
                    <Table rowKey="user_id" dataSource={referral} columns={referralColumns} pagination={false} scroll={{ x: 420 }} />
                  </>
                ),
              },
            ]}
          />
        </Card>
      </section>
    </>
  );
}

