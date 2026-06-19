import axios from "axios";

const api = axios.create({ baseURL: "/api" });

export const listStocks = () => api.get("/stocks").then((r) => r.data);

export const listSectors = () => api.get("/stocks/sectors").then((r) => r.data);

export const runBacktest = (config) =>
  api.post("/backtest/run", config).then((r) => r.data);

export const exportUrl = (format) => `/api/export/${format}`;

export default api;
