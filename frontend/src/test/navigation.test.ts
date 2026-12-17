import { describe, expect, it } from "vitest";
import { NAV_ITEMS } from "../constants/navigation";

describe("navigation config", () => {
  it("restricts Role Management to SUPER_ADMIN", () => {
    const rolesNav = NAV_ITEMS.find((n) => n.path === "/roles");
    expect(rolesNav?.roles).toEqual(["SUPER_ADMIN"]);
  });
});
