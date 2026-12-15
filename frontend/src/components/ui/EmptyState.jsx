import "./ui.css";

export function EmptyState({ icon = null, title, description, action = null }) {
  return (
    <div className="ui-state-box">
      {icon}
      {title && <h3>{title}</h3>}
      {description && <p>{description}</p>}
      {action}
    </div>
  );
}
