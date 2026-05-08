import { Component, ErrorInfo, ReactNode } from "react";
import { Result, Button } from "antd";

interface Props {
  children: ReactNode;
}
interface State {
  hasError: boolean;
}

export class ErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false };

  static getDerivedStateFromError(): State {
    return { hasError: true };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error("ErrorBoundary", error, info);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="app-content" style={{ display: "flex", alignItems: "center", justifyContent: "center", minHeight: "60vh" }}>
          <Result
            status="error"
            title="页面出错"
            subTitle="请刷新页面重试"
            extra={
              <Button type="primary" size="large" onClick={() => window.location.reload()}>
                刷新
              </Button>
            }
          />
        </div>
      );
    }
    return this.props.children;
  }
}
