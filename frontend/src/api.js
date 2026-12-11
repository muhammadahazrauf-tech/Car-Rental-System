import axios from "axios";

const api = axios.create({
  baseURL: `${import.meta.env.VITE_API_URL || "http://localhost:5000"}/api`,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

export const errMsg = (e) =>
  e.response?.data?.error || (e.code === "ERR_NETWORK" ? "Can't reach the server" : e.message);

export const money = (n) =>
  `${import.meta.env.VITE_CURRENCY || "PKR"} ${Number(n).toLocaleString()}`;

export default api;
