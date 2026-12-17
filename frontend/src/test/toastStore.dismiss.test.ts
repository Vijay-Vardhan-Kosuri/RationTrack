import { describe, expect, it } from "vitest";
import { extractErrorMessage } from "../api/client";
import { useToastStore } from "../store/toastStore";

describe("Frontend utility and store behavior", () => {
  it("handles toast removal and error extraction", () => {
    useToastStore.getState().addToast("info", "Item");
    const first = useToastStore.getState().toasts[0];
    if (first) useToastStore.getState().removeToast(first.id);
    expect(extractErrorMessage(new Error("fail"))).toBe("An unexpected error occurred.");
  });
});
