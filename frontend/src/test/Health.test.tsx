import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ToastProvider } from "../components/shared/Toast";
import { HealthExtras } from "../features/health/HealthExtras";
import { HealthWorkspace } from "../features/health/HealthWorkspace";
import { precheckFile } from "../features/health/ImageDropzone";
import type { HealthLimits } from "../types/health";

const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });

const LIMITS: HealthLimits = {
  formats: ["JPEG", "PNG"], media_types: ["image/jpeg", "image/png"], extensions: [".jpg", ".jpeg", ".png"],
  max_bytes: 10 * 1024 * 1024, max_megapixels: 40, min_side_px: 32,
};

const histogram = Array.from({ length: 64 }, (_, i) => (i === 0 || i === 63 ? 50 : 0));
// Shape of a real backend reply for a 100 × 100 image, half black and half white.
const RESULT = {
  status: "success", module: "health", analysis_id: "h-1", created_at: "2026-12-15T10:00:00+00:00",
  title: "Image quality — 100 × 100 PNG", summary: "PNG image, 100 × 100 pixels: 3 quality notes to check.",
  metrics: [{ key: "mean_brightness", label: "Mean brightness", value: 127.5, unit: "of 255", kind: "calculated", description: null, group: "Quality indicators" }],
  warnings: ["Bright areas clipped: 50.0 % (rule of thumb: at most 5 % of pixels at or above 250)."],
  assumptions: [], limitations: ["Technical image-quality indicators only. This is not a diagnosis."], provenance: [],
  details: {
    calculator: "image_quality",
    file: { format: "PNG", width: 100, height: 100, file_size_bytes: 300, mode: "L", bit_depth: 8, channels: "greyscale" },
    analysed_size: [100, 100], histogram, histogram_bins: 64, image_stored: false,
    notes: [
      { key: "brightness", label: "Brightness within the typical range", status: "ok", value: "127.5", rule: "mean between 40 and 215", explanation: "Balanced." },
      { key: "near_white", label: "Bright areas clipped", status: "check", value: "50.0 %", rule: "at most 5 %", explanation: "No detail at the top." },
    ],
  },
};

function mockBackend(reply: () => Response = () => json(RESULT)) {
  const requests: { url: string; init: RequestInit }[] = [];
  vi.stubGlobal("fetch", vi.fn(async (url: string, init: RequestInit) => {
    if (url === "/api/health/limits") return json(LIMITS);
    requests.push({ url, init });
    return reply();
  }));
  return requests;
}

const png = (name = "patient-jane-doe.png", bytes = 300) => new File([new Uint8Array(bytes)], name, { type: "image/png" });
const renderWorkspace = async () => {
  const view = render(<ToastProvider><HealthWorkspace /></ToastProvider>);
  await screen.findByLabelText("Image file");
  return view;
};

describe("HEALTH workspace", () => {
  let created: string[];
  let revoked: string[];
  // jsdom has no object URLs; record them instead and put the originals back afterwards.
  const original = { create: URL.createObjectURL, revoke: URL.revokeObjectURL };

  beforeEach(() => {
    created = [];
    revoked = [];
    let n = 0;
    URL.createObjectURL = vi.fn(() => { const url = `blob:preview-${++n}`; created.push(url); return url; });
    URL.revokeObjectURL = vi.fn((url: string) => { revoked.push(url); });
  });
  afterEach(() => {
    URL.createObjectURL = original.create;
    URL.revokeObjectURL = original.revoke;
    vi.unstubAllGlobals();
  });

  it("shows the disclaimer and privacy notice, and analyse is disabled until a file is chosen", async () => {
    mockBackend();
    await renderWorkspace();
    expect(screen.getByText(/does not diagnose, detect disease/)).toBeInTheDocument();
    expect(screen.getByText(/analysed in memory on the MEDISCAN server and is not stored/)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /analyse image quality/i })).toBeDisabled();
  });

  it("sends only the image bytes and shows notes, histogram and the not-stored notice", async () => {
    const requests = mockBackend();
    const u = userEvent.setup();
    await renderWorkspace();
    const file = png();
    await u.upload(screen.getByLabelText("Image file"), file);
    expect(screen.getByTestId("local-preview")).toHaveAttribute("src", "blob:preview-1");
    await u.click(screen.getByRole("button", { name: /analyse image quality/i }));

    expect(await screen.findByRole("heading", { name: "Image quality — 100 × 100 PNG" })).toBeInTheDocument();
    expect(requests).toHaveLength(1);
    expect(requests[0].url).toBe("/api/health/image-quality");
    expect(requests[0].init.body).toBe(file);  // raw bytes; no form data carrying the file name
    expect((requests[0].init.headers as Record<string, string>)["Content-Type"]).toBe("image/png");
    expect(JSON.stringify(requests[0].init.headers)).not.toContain("jane");
    const notes = screen.getByTestId("quality-notes");
    expect(within(notes).getByText("Bright areas clipped")).toBeInTheDocument();
    expect(within(notes).getByText("Check")).toBeInTheDocument();
    expect(screen.getByTestId("histogram-chart")).toBeInTheDocument();
    expect(screen.getByTestId("image-not-stored")).toHaveTextContent("Image not stored");
    expect(screen.getByText("Analysis complete")).toBeInTheDocument();
  });

  it("revokes the preview when the file changes, is removed, or the workspace is left", async () => {
    mockBackend();
    const u = userEvent.setup();
    const view = await renderWorkspace();
    await u.upload(screen.getByLabelText("Image file"), png("a.png"));
    await u.upload(screen.getByLabelText("Image file"), png("b.png"));
    expect(revoked).toEqual(["blob:preview-1"]);                 // changed
    await u.click(screen.getByRole("button", { name: /remove/i }));
    expect(revoked).toEqual(["blob:preview-1", "blob:preview-2"]); // removed
    expect(screen.queryByTestId("local-preview")).not.toBeInTheDocument();
    await u.upload(screen.getByLabelText("Image file"), png("c.png"));
    view.unmount();
    expect(revoked).toEqual(created);                            // left the page: every URL revoked
  });

  it("refuses wrong types and oversized files in the browser without uploading", async () => {
    const requests = mockBackend();
    const u = userEvent.setup({ applyAccept: false });
    await renderWorkspace();
    await u.upload(screen.getByLabelText("Image file"), new File(["hello"], "notes.txt", { type: "text/plain" }));
    expect(screen.getByRole("alert")).toHaveTextContent("Only JPEG and PNG images are accepted.");
    expect(screen.queryByTestId("local-preview")).not.toBeInTheDocument();
    expect(requests).toHaveLength(0);
  });

  it("shows the server's message for a damaged file without a toast", async () => {
    mockBackend(() => json({ status: "error", error: { code: "INVALID_INPUT", message: "The image could not be read; the file may be damaged or incomplete.", field: "file" } }, 400));
    const u = userEvent.setup();
    await renderWorkspace();
    await u.upload(screen.getByLabelText("Image file"), png());
    await u.click(screen.getByRole("button", { name: /analyse image quality/i }));
    expect(await screen.findByRole("alert")).toHaveTextContent("damaged or incomplete");
    expect(screen.queryByText("Analysis failed")).not.toBeInTheDocument();
  });

  it("treats an unsupported type reported by the server as an input error", async () => {
    mockBackend(() => json({ status: "error", error: { code: "UNSUPPORTED_MEDIA_TYPE", message: "Only JPEG and PNG images are accepted. This file appears to be a GIF image.", field: "file" } }, 415));
    const u = userEvent.setup();
    await renderWorkspace();
    await u.upload(screen.getByLabelText("Image file"), png("renamed.png"));
    await u.click(screen.getByRole("button", { name: /analyse image quality/i }));
    expect(await screen.findByRole("alert")).toHaveTextContent("GIF image");
    expect(screen.queryByText("Analysis failed")).not.toBeInTheDocument();
  });
});

describe("HEALTH pre-check and saved results", () => {
  it("pre-check accepts JPEG/PNG by type or extension and rejects empty or large files", () => {
    expect(precheckFile(png(), LIMITS)).toBeNull();
    expect(precheckFile(new File([new Uint8Array(5)], "scan.JPG", { type: "" }), LIMITS)).toBeNull();
    expect(precheckFile(new File([], "empty.png", { type: "image/png" }), LIMITS)).toBe("The file is empty.");
    const big = new File([new Uint8Array(1)], "big.png", { type: "image/png" });
    Object.defineProperty(big, "size", { value: LIMITS.max_bytes + 1 });
    expect(precheckFile(big, LIMITS)).toMatch(/10 MB limit/);
  });

  it("a result reopened from History shows notes and that the image was not stored", () => {
    render(<HealthExtras result={RESULT as never} />);
    expect(screen.getByTestId("quality-notes")).toBeInTheDocument();
    expect(screen.getByTestId("image-not-stored")).toHaveTextContent("100 × 100 PNG");
    expect(screen.queryByTestId("local-preview")).not.toBeInTheDocument();
  });
});
