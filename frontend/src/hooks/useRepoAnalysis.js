import { useContext } from "react";
import { RepoContext } from "../context/repoContextObject";

export function useRepoAnalysis() {
  const context = useContext(RepoContext);
  if (!context) {
    throw new Error("useRepoAnalysis must be used within a RepoProvider.");
  }
  return context;
}
