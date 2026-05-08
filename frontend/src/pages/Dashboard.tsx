import { useState, useEffect } from "react";
import { Card, Row, Col, Spin, Statistic } from "antd";
import ReactECharts from "echarts-for-react";
import { api } from "../api/client";
import { chartBase, chartMobileGridWithRotatedLabel, chartColors } from "../styles/charts";
import { useIsMobile } from "../hooks/useWindowSize";

interface Summary {
  total_users: number;
  wecom_count: number;
  store_count: number;
  total_revenue: number;
  avg_order: number;
  core_user_count: number;
  core_user_pct: number;
  gender_dist: Record<string, number>;
  age_dist: Record<string, number>;
}

interface TrendItem {
  month: string;
  revenue: number;
  user_count: number;
}

interface FavoriteStore {
  store_id: number;
  store_name: string;
  user_count: number;
}

interface CrossStoreDist {
  store_count: number;
  user_count: number;
}

interface CrossStoreResp {
  distribution: CrossStoreDist[];
  cross_store_user_count: number;
  cross_store_user_pct: number;
  avg_stores_per_user: number;
}

export default function Dashboard() {
  const isMobile = useIsMobile();
  const [summary, setSummary] = useState<Summary | null>(null);
  const [trends, setTrends] = useState<TrendItem[]>([]);
  const [favoriteStores, setFavoriteStores] = useState<FavoriteStore[]>([]);
  const [crossStore, setCrossStore] = useState<CrossStoreResp | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get<Summary>("/api/dashboard/summary"),
      api.get<{ trends: TrendItem[] }>("/api/dashboard/trends"),
      api.get<{ by_store: FavoriteStore[] }>("/api/store-relation/favorite-stores"),
      api.get<CrossStoreResp>("/api/store-relation/cross-store"),
    ])
      .then(([r1, r2, r3, r4]) => {
        setSummary(r1.data);
        setTrends(r2.data.trends || []);
        setFavoriteStores(r3.data.by_store || []);
        setCrossStore(r4.data);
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

  const genderOption = summary
    ? {
        ...chartBase,
        title: { text: "性别分布", left: "center", textStyle: { fontSize: 14, color: "#1a2332" } },
        tooltip: { trigger: "item" },
        color: chartColors,
        series: [
          {
            type: "pie",
            radius: ["42%", "68%"],
            center: ["50%", "55%"],
            data: Object.entries(summary.gender_dist || {}).map(([name, value]) => ({ name, value })),
            emphasis: { itemStyle: { shadowBlur: 10, shadowOffsetX: 0 } },
          },
        ],
      }
    : null;

  const ageOption = summary
    ? {
        ...chartBase,
        title: { text: "年龄分布", left: "center", textStyle: { fontSize: 14, color: "#1a2332" } },
        tooltip: { trigger: "item" },
        color: chartColors,
        series: [
          {
            type: "pie",
            radius: ["42%", "68%"],
            center: ["50%", "55%"],
            data: Object.entries(summary.age_dist || {}).map(([name, value]) => ({ name, value })),
            emphasis: { itemStyle: { shadowBlur: 10, shadowOffsetX: 0 } },
          },
        ],
      }
    : null;

  const trendOption = trends.length
    ? {
        ...(isMobile ? chartMobileGridWithRotatedLabel : chartBase),
        title: {
          text: "近 6 个月趋势",
          left: "center",
          textStyle: { fontSize: isMobile ? 13 : 14, color: "#1a2332" },
        },
        tooltip: { trigger: "axis" },
        legend: {
          data: ["营收(元)", "消费用户数"],
          bottom: isMobile ? 4 : 0,
          textStyle: { fontSize: isMobile ? 11 : 12 },
          itemGap: isMobile ? 12 : 16,
        },
        color: [chartColors[0], chartColors[1]],
        xAxis: {
          type: "category",
          data: trends.map((t) => t.month),
          axisLine: { lineStyle: { color: "#e8eef4" } },
          axisLabel: {
            fontSize: isMobile ? 10 : 12,
            interval: 0,
            rotate: isMobile ? 40 : 0,
            margin: isMobile ? 10 : 8,
          },
        },
        yAxis: [
          {
            type: "value",
            name: "营收",
            nameTextStyle: { fontSize: isMobile ? 10 : 12 },
            splitLine: { lineStyle: { color: "#e8eef4", type: "dashed" } },
            axisLabel: { fontSize: isMobile ? 10 : 12 },
          },
          {
            type: "value",
            name: "用户数",
            nameTextStyle: { fontSize: isMobile ? 10 : 12 },
            splitLine: { show: false },
            axisLabel: { fontSize: isMobile ? 10 : 12 },
          },
        ],
        series: [
          {
            name: "营收(元)",
            type: "bar",
            barWidth: isMobile ? "28%" : "36%",
            data: trends.map((t) => t.revenue),
          },
          {
            name: "消费用户数",
            type: "line",
            yAxisIndex: 1,
            smooth: true,
            symbolSize: isMobile ? 6 : 8,
            data: trends.map((t) => t.user_count),
          },
        ],
      }
    : null;

  return (
    <>
      <h1 className="page-title">仪表盘</h1>
      {summary && (
        <section aria-label="核心指标">
          <Row gutter={[16, 16]}>
            <Col xs={24} sm={12} md={8} lg={4}>
              <Card className="stat-card">
                <Statistic title="总用户数" value={summary.total_users} />
              </Card>
            </Col>
            <Col xs={24} sm={12} md={8} lg={4}>
              <Card className="stat-card">
                <Statistic title="企微好友数" value={summary.wecom_count} />
              </Card>
            </Col>
            <Col xs={24} sm={12} md={8} lg={4}>
              <Card className="stat-card">
                <Statistic title="门店数" value={summary.store_count} />
              </Card>
            </Col>
            <Col xs={24} sm={12} md={8} lg={4}>
              <Card className="stat-card">
                <Statistic title="总营收(元)" value={summary.total_revenue} precision={2} />
              </Card>
            </Col>
            <Col xs={24} sm={12} md={8} lg={4}>
              <Card className="stat-card">
                <Statistic title="客单价(元)" value={summary.avg_order} precision={2} />
              </Card>
            </Col>
            <Col xs={24} sm={12} md={8} lg={4}>
              <Card className="stat-card">
                <Statistic title="核心用户占比" value={summary.core_user_pct} suffix="%" />
                <div style={{ fontSize: 12, color: "var(--text-secondary)", marginTop: 4 }}>约 {summary.core_user_count} 人</div>
              </Card>
            </Col>
          </Row>
        </section>
      )}
      <section aria-label="趋势与画像" style={{ marginTop: "var(--spacing-section)" }}>
        <Row gutter={[16, 16]}>
          {trendOption && (
            <Col span={24}>
              <Card className="app-card">
                <div className="chart-responsive chart-trend-mobile" style={{ height: isMobile ? 280 : 320 }}>
                  <ReactECharts option={trendOption} style={{ height: "100%", width: "100%" }} />
                </div>
              </Card>
            </Col>
          )}
          {genderOption && (
            <Col xs={24} md={12}>
              <Card className="app-card">
                <div className="chart-responsive" style={{ height: 280 }}>
                  <ReactECharts option={genderOption} style={{ height: "100%", width: "100%" }} />
                </div>
              </Card>
            </Col>
          )}
          {ageOption && (
            <Col xs={24} md={12}>
              <Card className="app-card">
                <div className="chart-responsive" style={{ height: 280 }}>
                  <ReactECharts option={ageOption} style={{ height: "100%", width: "100%" }} />
                </div>
              </Card>
            </Col>
          )}
        </Row>
      </section>
      {(favoriteStores.length > 0 || crossStore) && (
        <section aria-label="门店与用户" style={{ marginTop: "var(--spacing-section)" }}>
          <h2 className="page-title" style={{ fontSize: 16, marginBottom: 16 }}>门店与用户</h2>
          <Row gutter={[16, 16]}>
            {crossStore && (
              <>
                <Col xs={24} sm={12} md={6}>
                  <Card className="stat-card">
                    <Statistic title="跨店用户数" value={crossStore.cross_store_user_count} />
                  </Card>
                </Col>
                <Col xs={24} sm={12} md={6}>
                  <Card className="stat-card">
                    <Statistic title="跨店用户占比" value={crossStore.cross_store_user_pct} suffix="%" />
                  </Card>
                </Col>
                <Col xs={24} sm={12} md={6}>
                  <Card className="stat-card">
                    <Statistic title="人均到店数" value={crossStore.avg_stores_per_user} />
                  </Card>
                </Col>
              </>
            )}
            {favoriteStores.length > 0 && (
              <Col xs={24} md={12}>
                <Card className="app-card" title="常去门店（首选门店用户分布）">
                  <div className="chart-responsive" style={{ height: 280 }}>
                    <ReactECharts
                      option={{
                        ...chartBase,
                        tooltip: { trigger: "axis" },
                        color: chartColors,
                        xAxis: {
                          type: "category",
                          data: favoriteStores.map((s) => s.store_name),
                          axisLabel: { rotate: 30, fontSize: 11 },
                          axisLine: { lineStyle: { color: "#e8eef4" } },
                        },
                        yAxis: { type: "value", splitLine: { lineStyle: { color: "#e8eef4", type: "dashed" } } },
                        series: [{ type: "bar", data: favoriteStores.map((s) => s.user_count), name: "用户数" }],
                      }}
                      style={{ height: "100%", width: "100%" }}
                    />
                  </div>
                </Card>
              </Col>
            )}
            {crossStore && crossStore.distribution.length > 0 && (
              <Col xs={24} md={12}>
                <Card className="app-card" title="跨店消费分布（到店数）">
                  <div className="chart-responsive" style={{ height: 280 }}>
                    <ReactECharts
                      option={{
                        ...chartBase,
                        tooltip: { trigger: "axis" },
                        color: [chartColors[1]],
                        xAxis: {
                          type: "category",
                          data: crossStore.distribution.map((d) => d.store_count + " 店"),
                          axisLine: { lineStyle: { color: "#e8eef4" } },
                        },
                        yAxis: { type: "value", splitLine: { lineStyle: { color: "#e8eef4", type: "dashed" } } },
                        series: [{ type: "bar", data: crossStore.distribution.map((d) => d.user_count), name: "用户数" }],
                      }}
                      style={{ height: "100%", width: "100%" }}
                    />
                  </div>
                </Card>
              </Col>
            )}
          </Row>
        </section>
      )}
    </>
  );
}
