// Temporary in-browser preview of the chosen image. The object URL lives only as long as this
// component shows the same file: it is revoked when the file changes, is removed, or the page is left.
import { useEffect, useState } from "react";
import { Card } from "../../components/ui/Card";

export function LocalPreview({ file }: { file: File }) {
  const [url, setUrl] = useState<string | null>(null);

  useEffect(() => {
    const objectUrl = URL.createObjectURL(file);
    setUrl(objectUrl);
    return () => URL.revokeObjectURL(objectUrl);
  }, [file]);

  if (!url) return null;
  return (
    <Card className="p-4 print:hidden">
      <img src={url} alt="Preview of the chosen image" data-testid="local-preview"
        className="mx-auto max-h-80 w-auto max-w-full rounded-xl object-contain" />
      <p className="mt-2 text-center text-xs text-ink-subtle">Preview shown only in this browser tab; it is not uploaded with the result or saved.</p>
    </Card>
  );
}
