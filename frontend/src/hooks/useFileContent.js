import { useEffect, useState } from "react";
import { getRepoFile } from "../services/repoService";
import { useRepoAnalysis } from "./useRepoAnalysis";

export function useFileContent(repoUrl, filePath) {
  const { fileCache, cacheFile } = useRepoAnalysis();
  const cached = filePath ? fileCache[filePath] : null;

  const [fetchResult, setFetchResult] = useState({
    key: null,
    error: null,
  });

  const requestKey = repoUrl && filePath ? `${repoUrl}::${filePath}` : null;

  useEffect(() => {
    if (!requestKey || cached) return;

    const controller = new AbortController();

    getRepoFile(repoUrl, filePath, { signal: controller.signal })
      .then((data) => {
        cacheFile(filePath, data);
        setFetchResult({ key: requestKey, error: null });
      })
      .catch((err) => {
        if (!err?.isCanceled) {
          setFetchResult({
            key: requestKey,
            error: err?.message || "Unable to load file content.",
          });
        }
      });

    return () => controller.abort();
  }, [requestKey, repoUrl, filePath, cached, cacheFile]);

  if (!requestKey) {
    return { data: null, loading: false, error: null };
  }

  if (cached) {
    return { data: cached, loading: false, error: null };
  }

  const hasErrorForCurrent = fetchResult.key === requestKey && fetchResult.error;
  return {
    data: null,
    loading: !hasErrorForCurrent,
    error: hasErrorForCurrent ? fetchResult.error : null,
  };
}
