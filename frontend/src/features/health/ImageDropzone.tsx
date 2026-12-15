// File chooser with drag and drop. Checks type and size in the browser first for quick feedback;
// the server still validates the actual file contents.
import { clsx } from "clsx";
import { ImageUp, X } from "lucide-react";
import { useId, useState, type DragEvent } from "react";
import type { HealthLimits } from "../../types/health";

/** A problem the browser can spot before uploading, or null. */
export function precheckFile(file: File, limits: HealthLimits): string | null {
  const name = file.name.toLowerCase();
  const typeOk = limits.media_types.includes(file.type) || limits.extensions.some((ext) => name.endsWith(ext));
  if (!typeOk) return `Only ${limits.formats.join(" and ")} images are accepted.`;
  if (file.size === 0) return "The file is empty.";
  if (file.size > limits.max_bytes) return `The file is larger than the ${Math.round(limits.max_bytes / 1024 / 1024)} MB limit.`;
  return null;
}

export function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KiB`;
  return `${(bytes / 1024 / 1024).toFixed(2)} MiB`;
}

export function ImageDropzone({ limits, file, onChoose, onClear, disabled }: {
  limits: HealthLimits;
  file: File | null;
  onChoose: (file: File) => void;
  onClear: () => void;
  disabled?: boolean;
}) {
  const id = useId();
  const [dragging, setDragging] = useState(false);

  function drop(event: DragEvent) {
    event.preventDefault();
    setDragging(false);
    const dropped = event.dataTransfer.files[0];
    if (dropped && !disabled) onChoose(dropped);
  }

  return (
    <div>
      <label
        htmlFor={id}
        onDragOver={(event) => { event.preventDefault(); setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={drop}
        className={clsx(
          "flex cursor-pointer flex-col items-center rounded-2xl border-2 border-dashed px-6 py-8 text-center transition-colors",
          "has-[:focus-visible]:outline-3 has-[:focus-visible]:outline-teal",
          dragging ? "border-teal bg-teal-soft/60" : "border-line bg-ivory/60 hover:bg-sand/60",
        )}
      >
        <ImageUp className="mb-3 size-8 text-teal" aria-hidden />
        <span className="text-sm font-semibold text-ink">Choose an image or drop it here</span>
        <span className="mt-1 text-xs text-ink-subtle">
          {limits.formats.join(" or ")} · up to {Math.round(limits.max_bytes / 1024 / 1024)} MB and {limits.max_megapixels} megapixels ·
          at least {limits.min_side_px} × {limits.min_side_px} px
        </span>
        <input
          id={id}
          type="file"
          accept={[...limits.extensions, ...limits.media_types].join(",")}
          className="sr-only"
          disabled={disabled}
          aria-label="Image file"
          onChange={(event) => {
            const chosen = event.target.files?.[0];
            if (chosen) onChoose(chosen);
            event.target.value = ""; // allow choosing the same file again
          }}
        />
      </label>
      {file && (
        <div className="mt-3 flex items-center justify-between gap-3 rounded-xl bg-surface px-4 py-2.5 text-sm ring-1 ring-line">
          <span className="min-w-0 truncate text-ink" data-testid="chosen-file">
            {file.name} <span className="text-ink-subtle">· {formatBytes(file.size)}</span>
          </span>
          <button type="button" onClick={onClear} disabled={disabled}
            className="inline-flex shrink-0 items-center gap-1 rounded-full px-2 py-1 text-xs font-semibold text-ink-muted ring-1 ring-line hover:bg-sand">
            <X className="size-3.5" aria-hidden /> Remove
          </button>
        </div>
      )}
      <p className="mt-2 text-xs text-ink-subtle">The file name is shown only here, in your browser; it is not sent or saved.</p>
    </div>
  );
}
