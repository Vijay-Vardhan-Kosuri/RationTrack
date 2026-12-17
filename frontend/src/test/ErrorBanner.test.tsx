import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { ErrorBanner } from "../components/common/ErrorBanner";

describe("ErrorBanner", () => {
  it("renders error alert message", () => {
    render(<ErrorBanner message="Network timeout" />);
    expect(screen.getByText("Network timeout")).toBeInTheDocument();
  });
});
