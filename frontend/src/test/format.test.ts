import { describe, expect, it } from "vitest";
import { formatValue } from "../utils/format";

describe("formatValue", () => {
  it("keeps six significant figures and never rounds small values to zero", () => {
    expect(formatValue(8.03859e-5)).toBe("0.0000803859");
    expect(formatValue(12.076247942951179)).toBe("12.0762");
    expect(formatValue(0.1581138830084)).toBe("0.158114");
  });

  it("shows CHEM values exactly as before", () => {
    expect(formatValue(180.159)).toBe("180.159");
    expect(formatValue(180.0423)).toBe("180.042");
    expect(formatValue(1.31)).toBe("1.31");
    expect(formatValue(63.6)).toBe("63.6");
  });

  it("handles integers, large numbers, booleans, text and missing values", () => {
    expect(formatValue(4)).toBe("4");
    expect(formatValue(10000000)).toBe("10000000");
    expect(formatValue(true)).toBe("Yes");
    expect(formatValue("C9H8O4")).toBe("C9H8O4");
    expect(formatValue(null)).toBe("—");
  });
});
