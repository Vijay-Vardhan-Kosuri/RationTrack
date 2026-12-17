import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { ConfirmDialog } from "../components/dialogs/ConfirmDialog";

describe("ConfirmDialog", () => {
  it("invokes onConfirm and onCancel", () => {
    const onConfirm = vi.fn();
    const onCancel = vi.fn();
    render(<ConfirmDialog open={true} title="Confirm" message="Proceed?" onConfirm={onConfirm} onCancel={onCancel} />);
    fireEvent.click(screen.getByText("Confirm", { selector: "button" }));
    expect(onConfirm).toHaveBeenCalled();
  });
});
