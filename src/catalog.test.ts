import { describe, expect, it } from "vitest";
import { filterProducts, products } from "./catalog";

describe("filterProducts", () => {
  it("returns all products for an empty all-domain query", () => {
    expect(filterProducts(products, "", "all")).toHaveLength(products.length);
  });

  it("filters by domain", () => {
    expect(filterProducts(products, "", "research").every((item) => item.domain === "research")).toBe(true);
  });

  it("searches product identifiers and names", () => {
    expect(filterProducts(products, "PS-R-01", "all").map((item) => item.name)).toEqual(["Research Workspace"]);
    expect(filterProducts(products, "prototype", "all").map((item) => item.name)).toContain("Prototype & Test");
  });

  it("returns no products for an unmatched query", () => {
    expect(filterProducts(products, "not-a-product", "all")).toEqual([]);
  });
});

describe("product maturity", () => {
  it("does not label the initial Research Workspace and Manager slices as operational", () => {
    expect(products.find((item) => item.id === "PS-R-01")?.maturity).toBe("development");
    expect(products.find((item) => item.id === "PS-M-01")?.maturity).toBe("development");
  });

  it("keeps products without implementation at concept maturity", () => {
    expect(products.filter((item) => item.id !== "PS-R-01" && item.id !== "PS-M-01")
      .every((item) => item.maturity === "concept")).toBe(true);
  });
});
