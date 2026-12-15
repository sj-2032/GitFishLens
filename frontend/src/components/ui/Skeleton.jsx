import "./ui.css";

export function Skeleton({ width = "100%", height = 16, className = "" }) {
  return (
    <div
      className={`ui-skeleton ${className}`.trim()}
      style={{ width, height }}
      aria-hidden="true"
    />
  );
}
