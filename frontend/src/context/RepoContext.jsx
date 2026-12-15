import { useCallback, useReducer, useRef } from "react";
import { RepoContext } from "./repoContextObject";
import { getRepoInfo, getRepoTree } from "../services/repoService";
import { parseGitHubUrl } from "../utils/githubUrl";

const initialState = {
  repoUrl: "",
  owner: "",
  repo: "",
  info: null,
  treeData: null,
  status: "idle", // 'idle' | 'loading' | 'success' | 'error'
  error: null,
  fileCache: {},
};

function repoReducer(state, action) {
  switch (action.type) {
    case "ANALYSIS_START":
      return {
        ...initialState,
        repoUrl: action.payload.repoUrl,
        owner: action.payload.owner,
        repo: action.payload.repo,
        status: "loading",
      };
    case "ANALYSIS_SUCCESS":
      return {
        ...state,
        info: action.payload.info,
        treeData: action.payload.treeData,
        status: "success",
        error: null,
      };
    case "ANALYSIS_ERROR":
      return {
        ...state,
        info: null,
        treeData: null,
        status: "error",
        error: action.payload,
      };
    case "CACHE_FILE":
      return {
        ...state,
        fileCache: {
          ...state.fileCache,
          [action.payload.path]: action.payload.data,
        },
      };
    case "RESET":
      return initialState;
    default:
      return state;
  }
}

export function RepoProvider({ children }) {
  const [state, dispatch] = useReducer(repoReducer, initialState);
  const abortRef = useRef(null);

  const analyzeRepository = useCallback(async (rawUrl) => {
    const parsed = parseGitHubUrl(rawUrl);
    if (!parsed) {
      const message = "Please enter a valid GitHub repository URL (e.g. https://github.com/owner/repo).";
      dispatch({ type: "ANALYSIS_ERROR", payload: message });
      return { ok: false, error: message };
    }

    if (abortRef.current) {
      abortRef.current.abort();
    }
    const controller = new AbortController();
    abortRef.current = controller;

    dispatch({
      type: "ANALYSIS_START",
      payload: {
        repoUrl: parsed.normalizedUrl,
        owner: parsed.owner,
        repo: parsed.repo,
      },
    });

    try {
      const [info, treeData] = await Promise.all([
        getRepoInfo(parsed.normalizedUrl, { signal: controller.signal }),
        getRepoTree(parsed.normalizedUrl, { signal: controller.signal }),
      ]);

      dispatch({
        type: "ANALYSIS_SUCCESS",
        payload: { info, treeData },
      });

      return { ok: true, owner: parsed.owner, repo: parsed.repo, info, treeData };
    } catch (err) {
      if (err?.isCanceled) {
        return { ok: false, canceled: true };
      }
      const message = err?.message || "Something went wrong. Please check your backend.";
      dispatch({ type: "ANALYSIS_ERROR", payload: message });
      return { ok: false, error: message };
    }
  }, []);

  const cacheFile = useCallback((path, data) => {
    dispatch({ type: "CACHE_FILE", payload: { path, data } });
  }, []);

  const resetRepository = useCallback(() => {
    if (abortRef.current) {
      abortRef.current.abort();
    }
    dispatch({ type: "RESET" });
  }, []);

  const value = {
    ...state,
    analyzeRepository,
    cacheFile,
    resetRepository,
  };

  return <RepoContext.Provider value={value}>{children}</RepoContext.Provider>;
}
