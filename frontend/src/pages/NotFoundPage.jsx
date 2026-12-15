import { Link } from "react-router-dom";
import { EmptyState } from "../components/ui/EmptyState";
import { Button } from "../components/ui/Button";

export function NotFoundPage() {
  return (
    <div className="container" style={{ paddingBlock: 80 }}>
      <EmptyState
        title="Page not found"
        description="The route you requested does not exist."
        action={
          <Link to="/">
            <Button variant="secondary">Back to Home</Button>
          </Link>
        }
      />
    </div>
  );
}
