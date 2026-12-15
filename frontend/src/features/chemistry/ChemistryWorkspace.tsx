// MEDISCAN CHEM workspace: enter SMILES, run the RDKit analysis on the server, show the result.
import { AlertTriangle, FlaskRound, Loader2, Play } from "lucide-react";
import { useId, useState, type FormEvent } from "react";
import { ResultView } from "../../components/shared/ResultView";
import { useToast } from "../../components/shared/Toast";
import { Button } from "../../components/ui/Button";
import { ApiError } from "../../services/apiClient";
import { analyzeSmiles } from "../../services/chemistryApi";
import type { ChemistryResult } from "../../types/chemistry";
import { StructureAndLipinski } from "./StructureAndLipinski";

/** Example INPUTS only. Every result is calculated by RDKit on the server. */
const EXAMPLES = [
  { name: "Aspirin", smiles: "CC(=O)Oc1ccccc1C(=O)O" },
  { name: "Caffeine", smiles: "Cn1c(=O)c2c(ncn2C)n(C)c1=O" },
  { name: "Paracetamol", smiles: "CC(=O)Nc1ccc(O)cc1" },
  { name: "Ibuprofen", smiles: "CC(C)Cc1ccc(cc1)C(C)C(=O)O" },
];

const inputClass =
  "w-full rounded-xl bg-surface px-4 py-2.5 text-sm text-ink ring-1 ring-line placeholder:text-ink-subtle focus:outline-none focus:ring-2 focus:ring-teal";

export function ChemistryWorkspace() {
  const [smiles, setSmiles] = useState("");
  const [name, setName] = useState("");
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ChemistryResult | null>(null);
  const { notify } = useToast();
  const smilesId = useId();
  const nameId = useId();
  const errorId = useId();

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!smiles.trim()) {
      setError("Enter a SMILES string, or choose an example.");
      return;
    }
    setRunning(true);
    setError(null);
    try {
      const analysis = await analyzeSmiles(smiles.trim(), name);
      setResult(analysis);
      notify("success", "Analysis complete", "Saved to history.");
    } catch (cause) {
      const message = cause instanceof Error ? cause.message : "The analysis failed.";
      // Invalid SMILES is shown next to the field; server or network problems also get a toast.
      setError(message);
      if (!(cause instanceof ApiError && cause.code === "INVALID_SMILES")) notify("error", "Analysis failed", message);
    } finally {
      setRunning(false);
    }
  }

  function applyExample(example: (typeof EXAMPLES)[number]) {
    setSmiles(example.smiles);
    setName(example.name);
    setError(null);
  }

  return (
    <div className="space-y-8">
      <form onSubmit={handleSubmit} noValidate className="space-y-4 print:hidden" aria-label="Analyse a molecule">
        <div className="grid gap-4 sm:grid-cols-[2fr_1fr]">
          <div>
            <label htmlFor={smilesId} className="mb-1.5 block text-sm font-semibold text-ink">SMILES</label>
            <input
              id={smilesId}
              value={smiles}
              onChange={(event) => setSmiles(event.target.value)}
              placeholder="e.g. CC(=O)Oc1ccccc1C(=O)O"
              spellCheck={false}
              autoComplete="off"
              aria-invalid={error ? true : undefined}
              aria-describedby={error ? errorId : undefined}
              className={`${inputClass} font-mono`}
            />
          </div>
          <div>
            <label htmlFor={nameId} className="mb-1.5 block text-sm font-semibold text-ink">
              Name <span className="font-normal text-ink-subtle">(optional)</span>
            </label>
            <input id={nameId} value={name} onChange={(event) => setName(event.target.value)} placeholder="e.g. Aspirin" maxLength={100} className={inputClass} />
          </div>
        </div>

        {error && (
          <p id={errorId} role="alert" className="flex items-start gap-2 rounded-xl bg-coral-soft/70 px-4 py-3 text-sm text-coral ring-1 ring-coral/20">
            <AlertTriangle className="mt-0.5 size-4 shrink-0" aria-hidden />
            {error}
          </p>
        )}

        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs font-semibold uppercase tracking-wide text-ink-subtle">Example inputs:</span>
            {EXAMPLES.map((example) => (
              <button
                key={example.name}
                type="button"
                onClick={() => applyExample(example)}
                className="inline-flex items-center gap-1.5 rounded-full bg-sand px-3 py-1 text-xs font-semibold text-ink-muted ring-1 ring-line hover:bg-sand-deep hover:text-ink"
              >
                <FlaskRound className="size-3.5" aria-hidden />{example.name}
              </button>
            ))}
          </div>
          <Button type="submit" disabled={running}>
            {running ? <Loader2 className="size-4 animate-spin" aria-hidden /> : <Play className="size-4" aria-hidden />}
            {running ? "Analysing…" : "Analyse molecule"}
          </Button>
        </div>
      </form>

      {result && (
        <div className="border-t border-line pt-8 print:border-0 print:pt-0">
          <ResultView result={result}>
            <StructureAndLipinski result={result} />
          </ResultView>
        </div>
      )}
    </div>
  );
}
