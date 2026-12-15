import "./ui.css";

export function Card({ children, interactive = false, className = "", ...props }) {
  return (
    <div
      className={`ui-card ${interactive ? "ui-card--interactive" : ""} ${className}`.trim()}
      {...props}
    >
      {children}
    </div>
  );
}
