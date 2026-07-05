type Props = {
  status?: string;
};

const DEFAULT_STATUS = "Unknown";

/**
 * Purpose: Renders a stylized status badge with colors indicating processing states.
 * Inputs: Props containing:
 *   - status: The status text (e.g. "pending", "matched", "rejected").
 * Outputs: JSX element representing the color-coded badge.
 */
export default function StatusBadge({ status }: Props) {
  // Normalize the value so all status checks follow the same format.
  const normalizedStatus = (status || "").toLowerCase().trim();

  // Pick a color that matches the current status.
  let badgeColorClass = "bg-slate-100 text-slate-800 border-slate-200";

  if (
    normalizedStatus === "pending" ||
    normalizedStatus === "validation_pending" ||
    normalizedStatus === "open" ||
    normalizedStatus === "uploaded"
  ) {
    badgeColorClass = "bg-blue-100 text-blue-800 border-blue-200";
  } else if (
    normalizedStatus === "pending_review" ||
    normalizedStatus === "review_pending" ||
    normalizedStatus === "pending_approval"
  ) {
    badgeColorClass = "bg-amber-100 text-amber-800 border-amber-200";
  } else if (
    normalizedStatus === "matched" ||
    normalizedStatus === "passed" ||
    normalizedStatus === "validated" ||
    normalizedStatus === "approved"
  ) {
    badgeColorClass = "bg-emerald-100 text-emerald-800 border-emerald-200";
  } else if (
    normalizedStatus === "rejected" ||
    normalizedStatus === "failed" ||
    normalizedStatus === "validation_failed" ||
    normalizedStatus === "closed"
  ) {
    badgeColorClass = "bg-rose-100 text-rose-800 border-rose-200";
  }

  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold border ${badgeColorClass}`}
    >
      {status || DEFAULT_STATUS}
    </span>
  );
}
