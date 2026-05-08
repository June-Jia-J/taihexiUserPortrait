import { useState, useEffect } from "react";
import { Card, Table, Spin } from "antd";
import { api } from "../api/client";

interface CoreTier {
  tier: number;
  label: string;
  user_count: number;
  avg_frequency: number;
  avg_monetary: number;
  feature: string;
}

interface PortraitItem {
  subtype: string;
  name_cn: string;
  description: string | null;
  features: string | null;
  strategy: string | null;
  user_count: number;
}

export default function Portrait() {
  const [coreTiers, setCoreTiers] = useState<CoreTier[]>([]);
  const [potential, setPotential] = useState<PortraitItem[]>([]);
  const [lowValue, setLowValue] = useState<PortraitItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get<{ tiers: CoreTier[] }>("/api/portrait/core"),
      api.get<{ items: PortraitItem[] }>("/api/portrait/potential"),
      api.get<{ items: PortraitItem[] }>("/api/portrait/low-value"),
    ])
      .then(([r1, r2, r3]) => {
        setCoreTiers(r1.data.tiers || []);
        setPotential(r2.data.items || []);
        setLowValue(r3.data.items || []);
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

  const tierColumns = [
    { title: "档位", dataIndex: "label", key: "label" },
    { title: "人数", dataIndex: "user_count", key: "user_count" },
    { title: "年均到店次数", dataIndex: "avg_frequency", key: "avg_frequency" },
    { title: "年均消费(元)", dataIndex: "avg_monetary", key: "avg_monetary", render: (v: number) => v?.toFixed(2) },
    { title: "特征", dataIndex: "feature", key: "feature" },
  ];

  const itemColumns = [
    { title: "子类", dataIndex: "name_cn", key: "name_cn" },
    { title: "用户数", dataIndex: "user_count", key: "user_count" },
    { title: "描述", dataIndex: "description", key: "description", ellipsis: true },
    { title: "特征", dataIndex: "features", key: "features", ellipsis: true },
    { title: "运营策略", dataIndex: "strategy", key: "strategy", ellipsis: true },
  ];

  return (
    <>
      <h1 className="page-title">用户画像详情</h1>
      <section aria-label="核心用户画像" style={{ marginBottom: "var(--spacing-section)" }}>
        <Card className="app-card" title="核心用户画像（近 365 天消费+频次分 5 档）">
          <Table
            rowKey="tier"
            dataSource={coreTiers}
            columns={tierColumns}
            pagination={false}
            scroll={{ x: 420 }}
          />
        </Card>
      </section>
      <section aria-label="潜力用户画像" style={{ marginBottom: "var(--spacing-section)" }}>
        <Card className="app-card" title="潜力用户画像">
          <Table
            rowKey="subtype"
            dataSource={potential}
            columns={itemColumns}
            pagination={false}
            scroll={{ x: 500 }}
          />
        </Card>
      </section>
      <section aria-label="低价值用户画像">
        <Card className="app-card" title="低价值用户画像">
          <Table
            rowKey="subtype"
            dataSource={lowValue}
            columns={itemColumns}
            pagination={false}
            scroll={{ x: 500 }}
          />
        </Card>
      </section>
    </>
  );
}
