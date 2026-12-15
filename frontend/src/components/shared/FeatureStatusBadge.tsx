import { CheckCircle2, CircleDashed, Loader } from "lucide-react";
import type { FeatureStatus } from "../../types/api";
import { Badge } from "../ui/Badge";

// Status is shown with an icon AND text, never colour alone (accessibility).
export function FeatureStatusBadge({ status }: { status: FeatureStatus }) {
  if (status === "implemented")
    return <Badge tone="success"><CheckCircle2 className="size-3.5" aria-hidden />Available</Badge>;
  if (status === "in_progress")
    return <Badge tone="warning"><Loader className="size-3.5" aria-hidden />In progress</Badge>;
  return <Badge tone="neutral"><CircleDashed className="size-3.5" aria-hidden />Planned</Badge>;
}
