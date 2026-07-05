import { describe, it, expect } from "vitest";
import { formatIndianCurrency } from "./format";

describe("formatIndianCurrency", () => {
  it("formats integer amounts in Indian currency grouping", () => {
    expect(formatIndianCurrency(120000)).toBe("1,20,000.00");
    expect(formatIndianCurrency(198560)).toBe("1,98,560.00");
    expect(formatIndianCurrency(234300)).toBe("2,34,300.00");
    expect(formatIndianCurrency(10000000)).toBe("1,00,00,000.00"); // 1 crore
  });

  it("formats float amounts with decimal parts correctly", () => {
    expect(formatIndianCurrency(234300.8)).toBe("2,34,300.80");
    expect(formatIndianCurrency(234300.836)).toBe("2,34,300.84");
    expect(formatIndianCurrency("35740.80")).toBe("35,740.80");
  });

  it("handles null, undefined, and invalid values gracefully", () => {
    expect(formatIndianCurrency(null)).toBe("0.00");
    expect(formatIndianCurrency(undefined)).toBe("0.00");
    expect(formatIndianCurrency("invalid-number")).toBe("0.00");
  });
});
