import { describe, expect, it } from "vitest";
import { formatCurrency, formatDate, formatNumber } from "../utils/formatters";

describe("formatters", () => {
  it("formats currency and numbers properly", () => {
    expect(formatCurrency("12.5")).toBe("₹12.50");
    expect(formatNumber(1500)).toBe("1,500");
    expect(formatDate(null)).toBe("—");
  });
});
