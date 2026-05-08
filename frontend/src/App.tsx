import { useState } from "react";
import { Routes, Route, useNavigate, useLocation } from "react-router-dom";
import { Layout, Menu, Button, Drawer } from "antd";
import { MenuOutlined } from "@ant-design/icons";
import { ErrorBoundary } from "./components/ErrorBoundary";
import { useIsMobile } from "./hooks/useWindowSize";
import Dashboard from "./pages/Dashboard";
import Pareto from "./pages/Pareto";
import Rfm from "./pages/Rfm";
import Segments from "./pages/Segments";
import Portrait from "./pages/Portrait";
import WecomValue from "./pages/WecomValue";
import Contribution from "./pages/Contribution";
import MemberLifecycle from "./pages/MemberLifecycle";
import Behavior from "./pages/Behavior";

const { Header, Content } = Layout;

const navItems = [
  { key: "/", label: "仪表盘" },
  { key: "/pareto", label: "帕累托分析" },
  { key: "/rfm", label: "RFM 分析" },
  { key: "/segments", label: "用户分类" },
  { key: "/portrait", label: "用户画像详情" },
  { key: "/wecom", label: "企微价值分层" },
  { key: "/contribution", label: "贡献度分析" },
  { key: "/member-lifecycle", label: "会员生命周期" },
  { key: "/behavior", label: "行为偏好" },
];

export default function App() {
  const navigate = useNavigate();
  const location = useLocation();
  const isMobile = useIsMobile();
  const [drawerOpen, setDrawerOpen] = useState(false);

  const onNav = (key: string) => {
    navigate(key);
    setDrawerOpen(false);
  };

  return (
    <ErrorBoundary>
      <Layout style={{ minHeight: "100vh", background: "transparent" }}>
        <Header
          className="app-header"
          style={{
            display: "flex",
            alignItems: "center",
            background: "var(--header-bg)",
            paddingInline: isMobile ? 16 : 24,
            height: 56,
            boxShadow: "0 2px 8px rgba(0, 0, 0, 0.15)",
          }}
        >
          <div
            className="app-header-title"
            style={{
              color: "#fff",
              marginRight: isMobile ? 12 : 32,
              fontWeight: 600,
              fontSize: isMobile ? "1rem" : "1.125rem",
              letterSpacing: "-0.02em",
              whiteSpace: "nowrap",
              flexShrink: 0,
            }}
          >
            泰合玺用户画像
          </div>
          {isMobile ? (
            <>
              <Button
                type="text"
                icon={<MenuOutlined />}
                onClick={() => setDrawerOpen(true)}
                style={{ color: "#fff", fontSize: 20, marginLeft: "auto" }}
                aria-label="打开菜单"
              />
              <Drawer
                title="导航"
                placement="right"
                open={drawerOpen}
                onClose={() => setDrawerOpen(false)}
                bodyStyle={{ padding: 0 }}
                styles={{ body: { padding: 0 } }}
              >
                <Menu
                  mode="inline"
                  selectedKeys={[location.pathname || "/"]}
                  items={navItems}
                  onClick={({ key }) => onNav(key)}
                  style={{ height: "100%", borderRight: 0 }}
                />
              </Drawer>
            </>
          ) : (
            <Menu
              theme="dark"
              mode="horizontal"
              selectedKeys={[location.pathname || "/"]}
              items={navItems}
              onClick={({ key }) => navigate(key)}
              style={{ flex: 1, minWidth: 0, border: "none", background: "transparent" }}
            />
          )}
        </Header>
        <Content style={{ flex: 1, minWidth: 0 }}>
          <main className="app-content">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/pareto" element={<Pareto />} />
              <Route path="/rfm" element={<Rfm />} />
              <Route path="/segments" element={<Segments />} />
              <Route path="/portrait" element={<Portrait />} />
              <Route path="/wecom" element={<WecomValue />} />
              <Route path="/contribution" element={<Contribution />} />
              <Route path="/member-lifecycle" element={<MemberLifecycle />} />
              <Route path="/behavior" element={<Behavior />} />
            </Routes>
          </main>
        </Content>
      </Layout>
    </ErrorBoundary>
  );
}
