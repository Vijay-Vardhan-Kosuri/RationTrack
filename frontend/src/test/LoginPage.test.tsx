import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { LoginPage } from "../features/authentication/LoginPage";

describe("LoginPage", () => {
  it("renders login form and demo role buttons", () => {
    render(<MemoryRouter><LoginPage /></MemoryRouter>);
    expect(screen.getByText("RationTrack PDS")).toBeInTheDocument();
    fireEvent.click(screen.getByText("Super Admin"));
    const emailInput = screen.getByLabelText("Email Address") as HTMLInputElement;
    expect(emailInput.value).toBe("superadmin@rationtrack.gov.in");
  });
});
