import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { EmptyState } from "../components/common/EmptyState";

describe("EmptyState", () => {
  it("renders title and description", () => {
    render(<EmptyState title="No Beneficiaries" description="Register a new household." />);
    expect(screen.getByText("No Beneficiaries")).toBeInTheDocument();
    expect(screen.getByText("Register a new household.")).toBeInTheDocument();
  });
});
