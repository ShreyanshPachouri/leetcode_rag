"use client";

import { useState } from "react";

import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { getHints } from "@/lib/api";
import type { Hints, Solution } from "@/lib/types";

type Props = { statement: string; matches: Solution[] };

function toSteps(hints: Hints, matches: Solution[]) {
  const past = matches.find((match) => match.frontend_id === String(hints.past_problem));

  return [
    { title: "Nudge", body: hints.nudge },
    past
      ? { title: `Past work: ${past.frontend_id}. ${past.title}`, body: hints.past_work }
      : { title: "Past work", body: "None of the past problems is close enough to help here." },
    { title: "Key idea", body: hints.key_idea },
    { title: "Plan", body: hints.plan },
  ];
}

export function HintSteps({ statement, matches }: Props) {
  const [hints, setHints] = useState<Hints | null>(null);
  const [shown, setShown] = useState(1);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleStart() {
    setLoading(true);
    setError("");
    try {
      setHints(await getHints(statement, matches.map((match) => match.frontend_id)));
    } catch (error) {
      setError((error as Error).message);
    } finally {
      setLoading(false);
    }
  }

  if (loading) {
    return (
      <div className="space-y-3">
        <p className="text-muted-foreground">Solving the problem first, then writing hints...</p>
        <Skeleton className="h-20 rounded-xl" />
      </div>
    );
  }

  if (!hints) {
    return (
      <div className="space-y-3">
        <Button onClick={handleStart}>Give me a hint</Button>
        {error && (
          <p role="alert" className="text-destructive">
            {error}
          </p>
        )}
      </div>
    );
  }

  const steps = toSteps(hints, matches);

  return (
    <div className="space-y-3">
      <ol className="space-y-3">
        {steps.slice(0, shown).map(({ title, body }) => (
          <li key={title} className="space-y-1 rounded-xl border p-4">
            <h3 className="font-medium">{title}</h3>
            {typeof body === "string" ? (
              <p className="leading-relaxed">{body}</p>
            ) : (
              <ol className="list-decimal space-y-1 pl-5 leading-relaxed">
                {body.map((line) => (
                  <li key={line}>{line}</li>
                ))}
              </ol>
            )}
          </li>
        ))}
      </ol>
      {shown < steps.length && (
        <Button onClick={() => setShown(shown + 1)}>
          Next hint ({shown} of {steps.length})
        </Button>
      )}
    </div>
  );
}
