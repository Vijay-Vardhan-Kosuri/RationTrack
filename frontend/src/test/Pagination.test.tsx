import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { Pagination } from "../components/common/Pagination";

describe("Pagination", () => {
  it("calls onPageChange when clicking Next", () => {
    const onPageChange = vi.fn();
    render(<Pagination page={1} totalPages={3} totalCount={55} onPageChange={onPageChange} />);
    fireEvent.click(screen.getByText("Next"));
    expect(onPageChange).toHaveBeenCalledWith(2);
  });
});
