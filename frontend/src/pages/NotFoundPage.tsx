import { Compass } from "lucide-react";
import { Link } from "react-router";
import { EmptyState } from "../components/shared/States";
import { buttonClasses } from "../components/ui/Button";

export function NotFoundPage() {
  return (
    <div className="py-10">
      <EmptyState icon={<Compass className="size-6" aria-hidden />} title="Page not found">
        <p>The page you requested does not exist.</p>
        <Link to="/" className={buttonClasses("primary", "mt-5")}>Back to dashboard</Link>
      </EmptyState>
    </div>
  );
}
