import axios from "axios";
import { env } from "../config/env";

export class ApiError extends Error {
  constructor(message, { status = null, code = "UNKNOWN_ERROR", isCanceled = false } = {}) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.isCanceled = isCanceled;
  }
}

export const apiClient = axios.create({
  baseURL: env.API_BASE_URL,
  timeout: 20000,
  headers: {
    Accept: "application/json",
  },
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (axios.isCancel(error) || error.code === "ERR_CANCELED") {
      return Promise.reject(
        new ApiError("Request was canceled.", {
          code: "ERR_CANCELED",
          isCanceled: true,
        })
      );
    }

    if (error.code === "ECONNABORTED") {
      return Promise.reject(
        new ApiError("Request timed out. The backend or GitHub API took too long to respond.", {
          status: 504,
          code: "TIMEOUT",
        })
      );
    }

    if (!error.response) {
      return Promise.reject(
        new ApiError("Unable to reach the RepoMind backend. Make sure the API server is running.", {
          code: "NETWORK_ERROR",
        })
      );
    }

    const { status, data } = error.response;
    const detail = typeof data?.detail === "string" ? data.detail : null;

    return Promise.reject(
      new ApiError(detail || `Request failed with status ${status}.`, {
        status,
        code: "HTTP_ERROR",
      })
    );
  }
);
