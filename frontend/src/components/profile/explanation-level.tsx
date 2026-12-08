"use client";

import { useState } from "react";

import { FormMessage } from "@/components/ui/field";
import { Panel } from "@/components/ui/panel";
import { useAuth } from "@/lib/auth";
import { EXPLANATION_LEVELS, levelOf, type ExplanationLevel } from "@/lib/explanation";

export function ExplanationLevelSettings() {
  const { user, setExplanationLevel } = useAuth();
  const [pending, setPending] = useState<ExplanationLevel | null>(null);
  const [message, setMessage] = useState<{ tone: "success" | "error"; text: string } | null>(null);
  const current = levelOf(user);

  async function choose(level: ExplanationLevel) {
    if (level === current || pending) return;
    setPending(level);
    setMessage(null);
    try {
      await setExplanationLevel(level);
      setMessage({ tone: "success", text: "Raven razlage je shranjena." });
    } catch (e) {
      setMessage({
        tone: "error",
        text: e instanceof Error ? e.message : "Ravni razlage ni bilo mogoče shraniti.",
      });
    } finally {
      setPending(null);
    }
  }

  return (
    <Panel title="Raven razlage">
      <p className="text-sm text-on-surface-variant">
        Izberi, koliko podrobnosti želiš v priporočilu builda.
      </p>
      <div role="radiogroup" aria-label="Raven razlage" className="flex flex-col gap-2">
        {EXPLANATION_LEVELS.map((option) => {
          const active = option.key === current;
          return (
            <button
              key={option.key}
              type="button"
              role="radio"
              aria-checked={active}
              disabled={pending !== null}
              onClick={() => void choose(option.key)}
              className={`flex flex-col items-start gap-0.5 rounded-sm border px-3 py-2 text-left transition-colors disabled:opacity-60 ${
                active
                  ? "hex-glow-gold border-primary bg-primary/10"
                  : "border-outline/50 bg-surface-container-low hover:border-primary/60"
              }`}
            >
              <span
                className={`font-label text-sm tracking-wide ${active ? "text-primary" : "text-on-surface"}`}
              >
                {pending === option.key ? "Shranjujem ..." : option.label}
                {active && <span className="ml-2 text-xs text-secondary">izbrano</span>}
              </span>
              <span className="text-xs text-on-surface-variant">{option.description}</span>
            </button>
          );
        })}
      </div>
      {message && <FormMessage tone={message.tone}>{message.text}</FormMessage>}
    </Panel>
  );
}
