export function formatDate(value?: string | null): string {
  if (!value) return "—";
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return value;
  return d.toLocaleDateString("en-IN", {
    year: "numeric",
    month: "short",
    day: "2-digit",
  });
}

export function formatDateTime(value?: string | null): string {
  if (!value) return "—";
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return value;
  return d.toLocaleString("en-IN", {
    year: "numeric",
    month: "short",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function formatCurrency(val: string | number): string {
  const num = typeof val === "string" ? parseFloat(val) : val;
  return `₹${(Number.isNaN(num) ? 0 : num).toFixed(2)}`;
}

export function formatNumber(val: string | number): string {
  const num = typeof val === "string" ? parseFloat(val) : val;
  return (Number.isNaN(num) ? 0 : num).toLocaleString("en-IN", { maximumFractionDigits: 2 });
}
