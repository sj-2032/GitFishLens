import "./ui.css";

export function Spinner({ size = 18, label = "Loading" }) {
  return (
    <span
      className="ui-spinner"
      style={{ width: size, height: size }}
      role="status"
      aria-label={label}
    />
  );
}
