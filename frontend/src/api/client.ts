import axios from "axios";
import { message } from "antd";

const baseURL = import.meta.env.VITE_API_BASE ?? "";

export const api = axios.create({
  baseURL: baseURL || (import.meta.env.DEV ? "http://localhost:8207" : ""),
  timeout: 15000,
  headers: { "Content-Type": "application/json" },
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    const msg = err.response?.data?.detail ?? err.message ?? "请求失败";
    message.error(String(msg));
    return Promise.reject(err);
  }
);
