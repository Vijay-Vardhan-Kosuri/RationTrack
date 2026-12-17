import { act, render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { ToastContainer } from "../components/common/ToastContainer";
import { useToastStore } from "../store/toastStore";

describe("ToastContainer", () => {
  it("displays toast notification from store", () => {
    act(() => {
      useToastStore.getState().addToast("success", "Saved successfully");
    });
    render(<ToastContainer />);
    expect(screen.getByText("Saved successfully")).toBeInTheDocument();
  });
});
