import { useState, useEffect } from "react";
import { Card, Table, Tabs, Spin } from "antd";
import ReactECharts from "echarts-for-react";
import { api } from "../api/client";
import { chartBase, chartMobileGridWithRotatedLabel, chartColors } from "../styles/charts";
import { useIsMobile } from "../hooks/useWindowSize";

interface SegmentOverview {
  segment_type: string;
  name_cn: string;
  user_count: number;
  user_pct: number;
  revenue: number;
  revenue_pct: number;
}

interface SegmentComparison {
  segment_type: string;
  name_cn: string;
  user_count: number;
  user_pct: number;
  revenue: number;
  revenue_pct: number;
  avg_order: number;
  avg_frequency: number;
}

interface SegmentItem {
  subtype: string;
  name_cn: string;
  description: string | null;
  features: string | null;
  strategy: string | null;
  user_count: number;
}

export default function Segments() {
  const isMobile = useIsMobile();
  const [overview, setOverview] = useState<SegmentOverview[]>([]);
  const [comparison, setComparison] = useState<SegmentComparison[]>([]);
  const [detail, setDetail] = useState<Record<string, SegmentItem[]>>({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get("/api/segments/overview").then((r: { data: { segments: SegmentOverview[] } }) => {
      setOverview(r.data.segments || []);
    });
  }, []);

  useEffect(() => {
    api.get<{ segments: SegmentComparison[] }>("/api/segments/comparison").then((r) => {
      setComparison(r.data.segments || []);
    });
  }, []);

  useEffect(() => {
    Promise.all([
      api.get<{ items: SegmentItem[] }>("/api/segments/core"),
      api.get<{ items: SegmentItem[] }>("/api/segments/potential"),
      api.get<{ items: SegmentItem[] }>("/api/segments/low-value"),
    ])
      .then(([r1, r2, r3]) => {
        setDetail({
          core: r1.data.items || [],
          potential: r2.data.items || [],
          low_value: r3.data.items || [],
        });
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading && !overview.length) {
    return (
      <div className="page-loading">
        <Spin size="large" />
      </div>
    );
  }

  const pieOption = overview.length
    ? {
        ...chartBase,
        title: { text: "用户分类占比", left: "center", textStyle: { fontSize: 14, color: "#1a2332" } },
        tooltip: { trigger: "item" },
        color: chartColors,
        series: [
          {
            type: "pie",
            radius: ["42%", "68%"],
            center: ["50%", "55%"],
            data: overview.map((s) => ({ name: s.name_cn, value: s.user_count })),
            emphasis: { itemStyle: { shadowBlur: 10 } },
          },
        ],
      }
    : null;

  const columns = [
    { title: "分类", dataIndex: "name_cn", key: "name_cn" },
    { title: "用户数", dataIndex: "user_count", key: "user_count" },
    { title: "占比%", dataIndex: "user_pct", key: "user_pct" },
    { title: "营收(元)", dataIndex: "revenue", key: "revenue", render: (v: number) => v?.toFixed(2) },
    { title: "营收占比%", dataIndex: "revenue_pct", key: "revenue_pct" },
  ];

  const detailColumns = [
    { title: "子类", dataIndex: "name_cn", key: "name_cn" },
    { title: "用户数", dataIndex: "user_count", key: "user_count" },
    { title: "描述", dataIndex: "description", key: "description", ellipsis: true },
    { title: "特征", dataIndex: "features", key: "features", ellipsis: true },
    { title: "运营策略", dataIndex: "strategy", key: "strategy", ellipsis: true },
  ];

  return (
    <>
      <h1 className="page-title">用户分类</h1>
      {pieOption && (
        <section aria-label="分类概览图" style={{ marginBottom: "var(--spacing-section)" }}>
          <Card className="app-card">
            <div className="chart-responsive" style={{ height: 320 }}>
              <ReactECharts option={pieOption} style={{ height: "100%", width: "100%" }} />
            </div>
          </Card>
        </section>
      )}
      <section aria-label="分类概览表" style={{ marginBottom: "var(--spacing-section)" }}>
        <Card className="app-card" title="分类概览">
          <Table
            rowKey="segment_type"
            dataSource={overview}
            columns={columns}
            pagination={false}
            scroll={{ x: 480 }}
          />
        </Card>
      </section>
      {comparison.length > 0 && (
        <section aria-label="分类对比" style={{ marginBottom: "var(--spacing-section)" }}>
          <Card className="app-card" title="分类对比">
            <div className="chart-responsive" style={{ height: isMobile ? 300 : 320 }}>
              <ReactECharts
                option={(() => {
                  const base = isMobile ? chartMobileGridWithRotatedLabel : chartBase;
                  return {
                    ...base,
                    tooltip: { trigger: "axis" },
                    legend: {
                      data: ["用户数", "营收(元)", "客单价(元)", "人均频次"],
                      bottom: isMobile ? 4 : 0,
                      textStyle: { fontSize: isMobile ? 10 : 12 },
                      itemGap: isMobile ? 10 : 16,
                    },
                    color: chartColors,
                    grid: isMobile
                      ? { ...base.grid, right: 56, bottom: 52 }
                      : { ...base.grid, right: 56 },
                    xAxis: {
                      type: "category",
                      data: comparison.map((s) => s.name_cn),
                      axisLine: { lineStyle: { color: "#e8eef4" } },
                      axisLabel: {
                        fontSize: isMobile ? 10 : 12,
                        interval: 0,
                        rotate: isMobile ? 45 : 0,
                        margin: isMobile ? 14 : 8,
                      },
                    },
                    yAxis: [
                      {
                        type: "value",
                        name: "用户数/营收",
                        nameTextStyle: { fontSize: isMobile ? 10 : 12 },
                        position: "left",
                        splitLine: { lineStyle: { color: "#e8eef4", type: "dashed" } },
                        axisLabel: { fontSize: isMobile ? 10 : 12 },
                      },
                      {
                        type: "value",
                        name: "客单价",
                        nameTextStyle: { fontSize: isMobile ? 10 : 12 },
                        position: "right",
                        splitLine: { show: false },
                        axisLabel: { fontSize: isMobile ? 10 : 12 },
                      },
                      {
                        type: "value",
                        name: "人均频次",
                        nameTextStyle: { fontSize: isMobile ? 10 : 12 },
                        position: "right",
                        offset: isMobile ? 0 : 50,
                        splitLine: { show: false },
                        axisLabel: { fontSize: isMobile ? 10 : 12 },
                      },
                    ],
                    series: [
                      { name: "用户数", type: "bar", barWidth: isMobile ? "22%" : "28%", data: comparison.map((s) => s.user_count) },
                      { name: "营收(元)", type: "bar", barWidth: isMobile ? "22%" : "28%", data: comparison.map((s) => s.revenue) },
                      { name: "客单价(元)", type: "bar", barWidth: isMobile ? "22%" : "28%", yAxisIndex: 1, data: comparison.map((s) => s.avg_order) },
                      { name: "人均频次", type: "line", yAxisIndex: 2, data: comparison.map((s) => s.avg_frequency), symbolSize: isMobile ? 6 : 8 },
                    ],
                  };
                })()}
                style={{ height: "100%", width: "100%" }}
              />
            </div>
          </Card>
        </section>
      )}
      <section aria-label="分类详情与策略">
        <Card className="app-card" title="分类详情与运营策略">
          <Tabs
            items={[
              { key: "core", label: "核心用户群", children: <Table rowKey="subtype" dataSource={detail.core || []} columns={detailColumns} pagination={false} scroll={{ x: 500 }} /> },
              { key: "potential", label: "潜力用户群", children: <Table rowKey="subtype" dataSource={detail.potential || []} columns={detailColumns} pagination={false} scroll={{ x: 500 }} /> },
              { key: "low_value", label: "低价值用户群", children: <Table rowKey="subtype" dataSource={detail.low_value || []} columns={detailColumns} pagination={false} scroll={{ x: 500 }} /> },
            ]}
          />
        </Card>
      </section>
    </>
  );
}
