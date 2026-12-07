"use client";

import { useEffect, useState } from "react";

import { FormMessage } from "@/components/ui/field";
import { Panel } from "@/components/ui/panel";
import {
  fetchGamePlan,
  POINT_KIND_LABEL,
  sortPhases,
  type GamePlan,
  type GamePlanPhase,
  type TeamWindow,
} from "@/lib/analysis";

const WINDOW_CHIP: Record<TeamWindow["key"], string> = {
  early: "border-secondary/70 text-secondary",
  even: "border-outline/60 text-on-surface-variant",
  late: "border-primary/70 text-primary",
};

function PhaseColumn({ phase }: { phase: GamePlanPhase }) {
  return (
    <section className="flex flex-col gap-3 rounded-sm border border-outline/40 bg-surface-container-low p-3">
      <header className="flex items-baseline justify-between gap-2 border-b border-outline/30 pb-2">
        <h3 className="font-headline text-sm font-bold tracking-wide text-primary">{phase.label}</h3>
        <span className="font-mono text-xs text-muted">{phase.minutes}</span>
      </header>
      <ol className="flex flex-col gap-3">
        {phase.points.map((point, index) => (
          <li key={`${point.kind}-${index}`} className="flex gap-2">
            <span className="font-mono text-sm text-primary">{index + 1}.</span>
            <span className="flex min-w-0 flex-col gap-1">
              <span className="self-start rounded-sm border border-outline/50 px-1.5 py-0.5 font-label text-[10px] tracking-widest text-on-surface-variant uppercase">
                {POINT_KIND_LABEL[point.kind]}
              </span>
              <span className="text-sm text-on-surface">{point.text}</span>
              {point.reason && <span className="text-xs text-on-surface-variant">{point.reason}</span>}
            </span>
          </li>
        ))}
      </ol>
    </section>
  );
}

export function GamePlanPanel({ analysisId }: { analysisId: string }) {
  const [plan, setPlan] = useState<GamePlan | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    fetchGamePlan(analysisId)
      .then((result) => {
        if (!cancelled) setPlan(result);
      })
      .catch((e: unknown) => {
        if (!cancelled) setError(e instanceof Error ? e.message : "Načrta igre ni bilo mogoče naložiti.");
      });
    return () => {
      cancelled = true;
    };
  }, [analysisId]);

  return (
    <Panel
      title="Načrt igre"
      accent="secondary"
      action={
        plan && (
          <span
            className={`rounded-sm border px-2 py-0.5 font-label text-[10px] tracking-widest uppercase ${WINDOW_CHIP[plan.team_window.key]}`}
          >
            {plan.team_window.label}
          </span>
        )
      }
    >
      {error && <FormMessage tone="error">{error}</FormMessage>}
      {!plan && !error && <p className="text-sm text-on-surface-variant">Nalagam načrt ...</p>}
      {plan && (
        <>
          <p className="text-sm text-on-surface-variant">
            <span className="font-label text-xs tracking-widest text-secondary uppercase">Okno moči ekipe: </span>
            {plan.team_window.reason}
          </p>
          <div className="grid gap-4 lg:grid-cols-3" aria-label="Načrt po fazah igre">
            {sortPhases(plan.phases).map((phase) => (
              <PhaseColumn key={phase.key} phase={phase} />
            ))}
          </div>
        </>
      )}
    </Panel>
  );
}
