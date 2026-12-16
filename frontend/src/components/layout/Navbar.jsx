import { Link } from "react-router-dom";
import { useBackendHealth } from "../../hooks/useBackendHealth";
import { Badge } from "../ui/Badge";
import logo from "../../assets/repomind-logo.jpeg";
import "./layout.css";

const STATUS_MAP = {
  checking: { label: "Backend: Checking...", variant: "default" },
  connected: { label: "Backend: Connected", variant: "success" },
  disconnected: { label: "Backend: Disconnected", variant: "danger" },
};

export function Navbar() {
  const healthStatus = useBackendHealth();
  const badge = STATUS_MAP[healthStatus] || STATUS_MAP.checking;

  return (
    <header className="navbar">
      <div className="container navbar__inner">
        <Link to="/" className="navbar__brand">
          <img
            src={logo}
            alt="RepoMind"
            className="navbar__logo"
          />
        </Link>

        <div className="navbar__right">
          <Badge variant={badge.variant} dot>
            {badge.label}
          </Badge>
        </div>
      </div>
    </header>
  );
}
