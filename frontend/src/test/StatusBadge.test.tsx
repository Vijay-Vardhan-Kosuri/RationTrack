import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { StatusBadge } from "../components/common/StatusBadge";

describe("StatusBadge", () => {
  it("renders formatted status label", () => {
    render(<StatusBadge status="PARTIALLY_CLAIMED" />);
    expect(screen.getByText("PARTIALLY CLAIMED")).toBeInTheDocument();
  });
});
