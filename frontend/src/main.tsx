import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import { ConfigProvider } from "antd";
import zhCN from "antd/locale/zh_CN";
import App from "./App";
import "./App.css";

const theme = {
  token: {
    colorPrimary: "#1677ff",
    borderRadius: 12,
    colorBgContainer: "#ffffff",
    colorBorderSecondary: "rgba(0, 0, 0, 0.06)",
    boxShadowSecondary: "0 1px 3px rgba(0, 0, 0, 0.06)",
  },
  components: {
    Card: {
      borderRadiusLG: 12,
      boxShadowTertiary: "0 1px 3px rgba(0, 0, 0, 0.06)",
    },
    Button: {
      borderRadius: 8,
      controlHeight: 36,
    },
    Input: {
      borderRadius: 8,
      activeBorderColor: "#1677ff",
      hoverBorderColor: "#4096ff",
    },
    Table: {
      borderRadius: 0,
    },
    Menu: {
      itemBorderRadius: 8,
      itemMarginInline: 4,
    },
  },
};

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <ConfigProvider theme={theme} locale={zhCN}>
      <BrowserRouter>
        <App />
      </BrowserRouter>
    </ConfigProvider>
  </React.StrictMode>
);
