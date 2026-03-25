import axios from "axios";

const apiClient = axios.create({
  baseURL: "http://localhost:8000",
  timeout: 20000
});

function buildParams(filters = {}) {
  const params = {};
  if (filters.year) params.year = filters.year;
  if (filters.month) params.month = filters.month;
  if (filters.state) params.state = filters.state;
  if (filters.zip) params.zip = filters.zip;
  if (filters.facility) params.facility = filters.facility;
  return params;
}

export async function getOptions() {
  const { data } = await apiClient.get("/api/options");
  return data;
}

export async function getSummary(filters = {}) {
  const { data } = await apiClient.get("/api/summary", { params: buildParams(filters) });
  return data;
}

export async function getTable(filters = {}, page = 1, pageSize = 20) {
  const params = {
    ...buildParams(filters),
    page,
    pageSize
  };
  const { data } = await apiClient.get("/api/table", { params });
  return data;
}

export async function getAnalysis(filters = {}) {
  const { data } = await apiClient.get("/api/analysis", { params: buildParams(filters) });
  return data;
}
