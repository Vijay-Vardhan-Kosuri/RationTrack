import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { Modal } from "../components/dialogs/Modal";

describe("Modal", () => {
  it("renders when open and closes on button click", () => {
    const onClose = vi.fn();
    render(<Modal open={true} title="Test Modal" onClose={onClose}><div>Body Content</div></Modal>);
    expect(screen.getByText("Test Modal")).toBeInTheDocument();
    fireEvent.click(screen.getByLabelText("Close modal"));
    expect(onClose).toHaveBeenCalled();
  });
});
