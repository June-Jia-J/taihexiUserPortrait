import { useState, useEffect } from "react";
import { Card, Table, Spin } from "antd";
import ReactECharts from "echarts-for-react";
import { api } from "../api/client";
import { chartBase, chartMobileGridWithRotatedLabel, chartColors } from "../styles/charts";
import { useIsMobile } from "../hooks/useWindowSize";

interface ParetoRow {
  group_name: string;
  user_count: number;
  revenue: number;
  revenue_pct: number;
  cumulative_pct: number;
}

export default function Pareto() {
  const isMobile = useIsMobile();
  const [data, setData] = useState<ParetoRow[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get<{ data: ParetoRow[] }>("/api/pareto/data")
      .then((r) => setData(r.data.data || []))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="page-loading">
        <Spin size="large" />
      </div>
    );
  }

  const chartOption = data.length
    ? {
        ...(isMobile ? chartMobileGridWithRotatedLabel : chartBase),
        title: {
          text: "帕累托图",
          left: "center",
          textStyle: { fontSize: isMobile ? 13 : 14, color: "#1a2332" },
        },
        tooltip: { trigger: "axis" },
        legend: {
          data: ["营收", "累计占比"],
          bottom: isMobile ? 4 : 0,
          textStyle: { fontSize: isMobile ? 11 : 12 },
          itemGap: isMobile ? 12 : 16,
        },
        color: [chartColors[0], chartColors[1]],
        xAxis: {
          type: "category",
          data: data.map((d) => d.group_name),
          axisLine: { lineStyle: { color: "#e8eef4" } },
          axisLabel: {
            fontSize: isMobile ? 10 : 12,
            interval: 0,
            rotate: isMobile ? 45 : 0,
            margin: isMobile ? 12 : 8,
          },
        },
        yAxis: [
          {
            type: "value",
            name: "营收(元)",
            nameTextStyle: { fontSize: isMobile ? 10 : 12 },
            splitLine: { lineStyle: { color: "#e8eef4", type: "dashed" } },
            axisLabel: { fontSize: isMobile ? 10 : 12 },
          },
          {
            type: "value",
            name: "累计占比%",
            max: 100,
            nameTextStyle: { fontSize: isMobile ? 10 : 12 },
            splitLine: { show: false },
            axisLabel: { fontSize: isMobile ? 10 : 12 },
          },
        ],
        series: [
          {
            name: "营收",
            type: "bar",
            barWidth: isMobile ? "38%" : "48%",
            data: data.map((d) => d.revenue),
          },
          {
            name: "累计占比",
            type: "line",
            yAxisIndex: 1,
            smooth: true,
            symbolSize: isMobile ? 6 : 8,
            data: data.map((d) => d.cumulative_pct),
          },
        ],
      }
    : null;

  const columns = [
    { title: "分组", dataIndex: "group_name", key: "group_name" },
    { title: "用户数", dataIndex: "user_count", key: "user_count" },
    { title: "营收(元)", dataIndex: "revenue", key: "revenue", render: (v: number) => v?.toFixed(2) },
    { title: "营收占比%", dataIndex: "revenue_pct", key: "revenue_pct" },
    { title: "累计占比%", dataIndex: "cumulative_pct", key: "cumulative_pct" },
  ];

  return (
    <>
      <h1 className="page-title">帕累托分析</h1>
      {chartOption && (
        <section aria-label="帕累托图" style={{ marginBottom: "var(--spacing-section)" }}>
          <Card className="app-card">
            <div className="chart-responsive" style={{ height: isMobile ? 300 : 360 }}>
              <ReactECharts option={chartOption} style={{ height: "100%", width: "100%" }} />
            </div>
          </Card>
        </section>
      )}
      <section aria-label="分组数据">
        <Card className="app-card" title="分组数据">
          <Table
            rowKey="group_name"
            dataSource={data}
            columns={columns}
            pagination={false}
            scroll={{ x: 400 }}
          />
        </Card>
      </section>
    </>
  );
}
