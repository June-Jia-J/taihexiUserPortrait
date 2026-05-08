import { useState, useEffect } from "react";
import { Card, Spin, Row, Col } from "antd";
import ReactECharts from "echarts-for-react";
import { api } from "../api/client";
import { chartBase, chartColors } from "../styles/charts";

interface Dist {
  total: number;
  r_score_dist: Record<string, number>;
  f_score_dist: Record<string, number>;
  m_score_dist: Record<string, number>;
  rfm_type_dist: { rfm_type: string; count: number; pct: number }[];
}

interface HeatmapRF {
  r_score: number;
  f_score: number;
  count: number;
}

export default function Rfm() {
  const [dist, setDist] = useState<Dist | null>(null);
  const [heatmap, setHeatmap] = useState<HeatmapRF[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get<Dist>("/api/rfm/distribution"),
      api.get<{ heatmap_rf: HeatmapRF[] }>("/api/rfm/heatmap"),
    ])
      .then(([r1, r2]) => {
        setDist(r1.data);
        setHeatmap(r2.data.heatmap_rf || []);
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

  const scoreNames = { r_score_dist: "R(最近消费)", f_score_dist: "F(频次)", m_score_dist: "M(金额)" };
  const scoreCharts = dist
    ? (["r_score_dist", "f_score_dist", "m_score_dist"] as const).map((key) => ({
        key,
        title: scoreNames[key],
        data: Object.entries(dist[key] || {}).map(([s, v]) => ({ name: `得分${s}`, value: v })),
      }))
    : [];

  const typeOption = dist?.rfm_type_dist?.length
    ? {
        ...chartBase,
        title: { text: "RFM 用户类型分布", left: "center", textStyle: { fontSize: 14, color: "#1a2332" } },
        tooltip: { trigger: "item" },
        color: chartColors,
        series: [
          {
            type: "pie",
            radius: ["40%", "65%"],
            center: ["50%", "55%"],
            data: dist.rfm_type_dist.map((d) => ({ name: d.rfm_type, value: d.count })),
            emphasis: { itemStyle: { shadowBlur: 10 } },
          },
        ],
      }
    : null;

  const rRange = heatmap.length ? [...new Set(heatmap.map((d) => d.r_score))].sort((a, b) => a - b) : [];
  const fRange = heatmap.length ? [...new Set(heatmap.map((d) => d.f_score))].sort((a, b) => a - b) : [];
  const heatmapOption =
    heatmap.length && rRange.length && fRange.length
      ? {
          ...chartBase,
          title: { text: "R×F 热力图", left: "center", textStyle: { fontSize: 14, color: "#1a2332" } },
          tooltip: {},
          grid: { left: 64, right: 80, top: 48, bottom: 48 },
          xAxis: { type: "category", data: rRange.map((r) => `R${r}`), axisLine: { lineStyle: { color: "#e8eef4" } } },
          yAxis: { type: "category", data: fRange.map((f) => `F${f}`), axisLine: { lineStyle: { color: "#e8eef4" } } },
          visualMap: { min: 0, max: Math.max(...heatmap.map((d) => d.count)), calculable: true, right: 24, inRange: { color: ["#e8eef4", "#1677ff"] } },
          series: [
            {
              type: "heatmap",
              data: heatmap.map((d) => [rRange.indexOf(d.r_score), fRange.indexOf(d.f_score), d.count]),
              label: { show: true },
            },
          ],
        }
      : null;

  return (
    <>
      <h1 className="page-title">RFM 分析</h1>
      <section aria-label="权重说明" style={{ marginBottom: "var(--spacing-section)" }}>
        <Card className="app-card">
          <p style={{ margin: 0, color: "var(--text-secondary)" }}>
            R（最近消费）权重 30% / F（频次）权重 30% / M（金额）权重 40%
          </p>
        </Card>
      </section>
      <section aria-label="得分分布" style={{ marginBottom: "var(--spacing-section)" }}>
        <Row gutter={[16, 16]}>
          {scoreCharts.map((sc) => (
            <Col xs={24} sm={12} md={8} key={sc.key}>
              <Card className="app-card" title={sc.title}>
                <div className="chart-responsive" style={{ height: 220 }}>
                  <ReactECharts
                    option={{
                      ...chartBase,
                      tooltip: { trigger: "item" },
                      color: chartColors,
                      series: [{ type: "pie", radius: ["45%", "70%"], center: ["50%", "50%"], data: sc.data }],
                    }}
                    style={{ height: "100%", width: "100%" }}
                  />
                </div>
              </Card>
            </Col>
          ))}
        </Row>
      </section>
      {typeOption && (
        <section aria-label="类型分布" style={{ marginBottom: "var(--spacing-section)" }}>
          <Card className="app-card">
            <div className="chart-responsive" style={{ height: 320 }}>
              <ReactECharts option={typeOption} style={{ height: "100%", width: "100%" }} />
            </div>
          </Card>
        </section>
      )}
      {heatmapOption && (
        <section aria-label="热力图">
          <Card className="app-card">
            <div className="chart-responsive" style={{ height: 360 }}>
              <ReactECharts option={heatmapOption} style={{ height: "100%", width: "100%" }} />
            </div>
          </Card>
        </section>
      )}
    </>
  );
}
