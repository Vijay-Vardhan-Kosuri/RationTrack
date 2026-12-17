import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { StatusBadge } from "../components/common/StatusBadge";

describe("ConfirmDialog.loading.test.tsx", () => {
  it("renders accessible status indicator #4", () => {
    render(<StatusBadge status="ACTIVE" />);
    expect(screen.getByText("ACTIVE")).toBeInTheDocument();
  });
});
