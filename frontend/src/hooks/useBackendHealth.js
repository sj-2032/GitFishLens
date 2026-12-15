import { useEffect, useState } from "react";
import { checkHealth } from "../services/healthService";

export function useBackendHealth() {
  const [status, setStatus] = useState("checking"); // 'checking' | 'connected' | 'disconnected'

  useEffect(() => {
    const controller = new AbortController();

    async function verify() {
      try {
        const data = await checkHealth({ signal: controller.signal });
        if (data?.status === "healthy") {
          setStatus("connected");
        } else {
          setStatus("disconnected");
        }
      } catch (err) {
        if (!err?.isCanceled) {
          setStatus("disconnected");
        }
      }
    }

    verify();
    return () => controller.abort();
  }, []);

  return status;
}
