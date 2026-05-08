import { useEffect, useMemo, useState } from "react";
import { Card, Col, Row, Spin, Statistic, Table } from "antd";
import ReactECharts from "echarts-for-react";
import { api } from "../api/client";
import { chartBase, chartColors } from "../styles/charts";
import { useIsMobile } from "../hooks/useWindowSize";

interface AppointmentResp {
  by_channel: { channel: string; count: number }[];
  by_period: { period: string; count: number }[];
  cancel_rate: number;
}

interface TherapistResp {
  top_therapists: { therapist_id: number; therapist_name: string; count: number }[];
  rating_distribution: { rating: number; count: number }[];
  avg_fixed_rate: number;
  high_fixed_user_pct: number;
}

interface PaymentResp {
  by_method: { method: string; count: number; pct: number }[];
  stored_value_user_pct: number;
  coupon_use_pct: number;
}

export default function Behavior() {
  const isMobile = useIsMobile();
  const [loading, setLoading] = useState(true);
  const [appointment, setAppointment] = useState<AppointmentResp | null>(null);
  const [therapist, setTherapist] = useState<TherapistResp | null>(null);
  const [payment, setPayment] = useState<PaymentResp | null>(null);

  useEffect(() => {
    Promise.all([
      api.get<AppointmentResp>("/api/behavior/appointment"),
      api.get<TherapistResp>("/api/behavior/therapist?top_n=10"),
      api.get<PaymentResp>("/api/behavior/payment"),
    ])
      .then(([r1, r2, r3]) => {
        setAppointment(r1.data);
        setTherapist(r2.data);
        setPayment(r3.data);
      })
      .finally(() => setLoading(false));
  }, []);

  const channelOption = useMemo(() => {
    if (!appointment?.by_channel?.length) return null;
    return {
      ...chartBase,
      title: { text: "预约渠道分布", left: "center", textStyle: { fontSize: 14, color: "#1a2332" } },
      tooltip: { trigger: "item" },
      color: chartColors,
      series: [
        {
          type: "pie",
          radius: ["42%", "68%"],
          center: ["50%", "55%"],
          data: appointment.by_channel.map((c) => ({ name: c.channel, value: c.count })),
          emphasis: { itemStyle: { shadowBlur: 10 } },
        },
      ],
    };
  }, [appointment]);

  const periodOption = useMemo(() => {
    if (!appointment?.by_period?.length) return null;
    return {
      ...chartBase,
      title: { text: "预约时段分布", left: "center", textStyle: { fontSize: 14, color: "#1a2332" } },
      tooltip: { trigger: "axis" },
      color: [chartColors[0]],
      xAxis: { type: "category", data: appointment.by_period.map((p) => p.period), axisLabel: { rotate: isMobile ? 20 : 0 } },
      yAxis: { type: "value", splitLine: { lineStyle: { color: "#e8eef4", type: "dashed" } } },
      series: [{ type: "bar", name: "预约数", data: appointment.by_period.map((p) => p.count) }],
    };
  }, [appointment, isMobile]);

  const topTherapistOption = useMemo(() => {
    if (!therapist?.top_therapists?.length) return null;
    return {
      ...chartBase,
      title: { text: "技师偏好Top10（被选择次数）", left: "center", textStyle: { fontSize: 14, color: "#1a2332" } },
      tooltip: { trigger: "axis" },
      color: [chartColors[1]],
      xAxis: {
        type: "category",
        data: therapist.top_therapists.map((t) => t.therapist_name),
        axisLabel: { rotate: isMobile ? 25 : 0, fontSize: 11 },
      },
      yAxis: { type: "value", splitLine: { lineStyle: { color: "#e8eef4", type: "dashed" } } },
      series: [{ type: "bar", name: "次数", data: therapist.top_therapists.map((t) => t.count) }],
    };
  }, [therapist, isMobile]);

  const ratingOption = useMemo(() => {
    if (!therapist?.rating_distribution?.length) return null;
    return {
      ...chartBase,
      title: { text: "技师评价分布", left: "center", textStyle: { fontSize: 14, color: "#1a2332" } },
      tooltip: { trigger: "axis" },
      color: [chartColors[2]],
      xAxis: { type: "category", data: therapist.rating_distribution.map((r) => `${r.rating}分`) },
      yAxis: { type: "value", splitLine: { lineStyle: { color: "#e8eef4", type: "dashed" } } },
      series: [{ type: "bar", name: "次数", data: therapist.rating_distribution.map((r) => r.count) }],
    };
  }, [therapist]);

  const paymentOption = useMemo(() => {
    if (!payment?.by_method?.length) return null;
    return {
      ...chartBase,
      title: { text: "支付方式占比", left: "center", textStyle: { fontSize: 14, color: "#1a2332" } },
      tooltip: { trigger: "item" },
      color: chartColors,
      series: [
        {
          type: "pie",
          radius: ["42%", "68%"],
          center: ["50%", "55%"],
          data: payment.by_method.map((m) => ({ name: m.method, value: m.count })),
          emphasis: { itemStyle: { shadowBlur: 10 } },
        },
      ],
    };
  }, [payment]);

  if (loading) {
    return (
      <div className="page-loading">
        <Spin size="large" />
      </div>
    );
  }

  const paymentTableColumns = [
    { title: "支付方式", dataIndex: "method", key: "method" },
    { title: "交易数", dataIndex: "count", key: "count" },
    { title: "占比%", dataIndex: "pct", key: "pct" },
  ];

  return (
    <>
      <h1 className="page-title">行为偏好</h1>

      <section aria-label="预约习惯" style={{ marginBottom: "var(--spacing-section)" }}>
        <Card className="app-card" title="预约习惯">
          <Row gutter={[16, 16]} style={{ marginBottom: 12 }}>
            <Col xs={24} sm={8}>
              <Card className="stat-card">
                <Statistic title="取消率" value={appointment?.cancel_rate ?? 0} suffix="%" />
              </Card>
            </Col>
          </Row>
          <Row gutter={[16, 16]}>
            {channelOption && (
              <Col xs={24} md={12}>
                <div className="chart-responsive" style={{ height: 300 }}>
                  <ReactECharts option={channelOption} style={{ height: "100%", width: "100%" }} />
                </div>
              </Col>
            )}
            {periodOption && (
              <Col xs={24} md={12}>
                <div className="chart-responsive" style={{ height: 300 }}>
                  <ReactECharts option={periodOption} style={{ height: "100%", width: "100%" }} />
                </div>
              </Col>
            )}
          </Row>
        </Card>
      </section>

      <section aria-label="技师偏好" style={{ marginBottom: "var(--spacing-section)" }}>
        <Card className="app-card" title="技师偏好">
          <Row gutter={[16, 16]} style={{ marginBottom: 12 }}>
            <Col xs={24} sm={12} md={6}>
              <Card className="stat-card">
                <Statistic title="平均固定技师率" value={therapist?.avg_fixed_rate ?? 0} suffix="%" />
              </Card>
            </Col>
            <Col xs={24} sm={12} md={6}>
              <Card className="stat-card">
                <Statistic title="固定率≥60%用户占比" value={therapist?.high_fixed_user_pct ?? 0} suffix="%" />
              </Card>
            </Col>
          </Row>
          <Row gutter={[16, 16]}>
            {topTherapistOption && (
              <Col xs={24} md={12}>
                <div className="chart-responsive" style={{ height: 320 }}>
                  <ReactECharts option={topTherapistOption} style={{ height: "100%", width: "100%" }} />
                </div>
              </Col>
            )}
            {ratingOption && (
              <Col xs={24} md={12}>
                <div className="chart-responsive" style={{ height: 320 }}>
                  <ReactECharts option={ratingOption} style={{ height: "100%", width: "100%" }} />
                </div>
              </Col>
            )}
          </Row>
        </Card>
      </section>

      <section aria-label="支付偏好">
        <Card className="app-card" title="支付偏好">
          <Row gutter={[16, 16]} style={{ marginBottom: 12 }}>
            <Col xs={24} sm={12} md={6}>
              <Card className="stat-card">
                <Statistic title="储值用户占比" value={payment?.stored_value_user_pct ?? 0} suffix="%" />
              </Card>
            </Col>
            <Col xs={24} sm={12} md={6}>
              <Card className="stat-card">
                <Statistic title="优惠券使用率(交易)" value={payment?.coupon_use_pct ?? 0} suffix="%" />
              </Card>
            </Col>
          </Row>
          <Row gutter={[16, 16]}>
            {paymentOption && (
              <Col xs={24} md={12}>
                <div className="chart-responsive" style={{ height: 320 }}>
                  <ReactECharts option={paymentOption} style={{ height: "100%", width: "100%" }} />
                </div>
              </Col>
            )}
            <Col xs={24} md={12}>
              <Table rowKey="method" dataSource={payment?.by_method || []} columns={paymentTableColumns} pagination={false} scroll={{ x: 360 }} />
            </Col>
          </Row>
        </Card>
      </section>
    </>
  );
}

