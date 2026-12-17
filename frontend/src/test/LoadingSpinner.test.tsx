import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { LoadingSpinner } from "../components/common/LoadingSpinner";

describe("LoadingSpinner", () => {
  it("renders custom loading message", () => {
    render(<LoadingSpinner label="Fetching PDS data..." />);
    expect(screen.getByText("Fetching PDS data...")).toBeInTheDocument();
  });
});
