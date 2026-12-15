import { AlertCircle } from "lucide-react";
import "./ui.css";

export function ErrorBanner({ message, action = null, className = "" }) {
  if (!message) return null;

  return (
    <div className={`ui-error-banner ${className}`.trim()} role="alert">
      <AlertCircle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
      <div style={{ flex: 1 }}>{message}</div>
      {action}
    </div>
  );
}
