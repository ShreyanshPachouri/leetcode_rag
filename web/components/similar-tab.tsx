"use client";

import { useState, type FormEvent } from "react";

import { SolutionCard } from "@/components/solution-card";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { Textarea } from "@/components/ui/textarea";
import { findSimilar } from "@/lib/api";
import type { SimilarResult } from "@/lib/types";

const MIN_LENGTH = 100; // the API's limits
const MAX_LENGTH = 10_000;

type Props = { statement: string; onStatementChange: (text: string) => void };

export function SimilarTab({ statement, onStatementChange }: Props) {
  // the statement is saved with its result, so an edited one can't show old matches
  const [saved, setSaved] = useState<(SimilarResult & { statement: string }) | null>(null);
  const [showMatches, setShowMatches] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const length = statement.trim().length;
  const validLength = length >= MIN_LENGTH && length <= MAX_LENGTH;
  const result = saved?.statement === statement ? saved : null;

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError("");
    setSaved(null);
    setShowMatches(false);
    try {
      setSaved({ ...(await findSimilar(statement)), statement });
    } catch (error) {
      setError((error as Error).message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <form onSubmit={handleSubmit} className="space-y-3">
        <label htmlFor="statement" className="font-medium">
          Paste the full problem statement
        </label>
        <Textarea
          id="statement"
          className="mt-2 max-h-80 min-h-40"
          placeholder="Include the examples and constraints. They help find the right technique."
          value={statement}
          disabled={loading}
          onChange={(event) => onStatementChange(event.target.value)}
        />
        <div className="flex items-center justify-between gap-3">
          <p className="text-muted-foreground">
            {length < MIN_LENGTH && `At least ${MIN_LENGTH} characters (${length} so far)`}
            {length > MAX_LENGTH && `Too long: ${length} of ${MAX_LENGTH} characters`}
          </p>
          <Button type="submit" disabled={loading || !validLength}>
            Analyze
          </Button>
        </div>
      </form>

      {loading && (
        <div className="space-y-4">
          <p className="text-muted-foreground">
            Working out the technique and searching my solutions. This takes a few seconds, or
            about a minute if the server was asleep.
          </p>
          <Skeleton className="h-24 rounded-xl" />
        </div>
      )}

      {error && (
        <p role="alert" className="text-destructive">
          {error}
        </p>
      )}

      {result && !showMatches && (
        <section className="space-y-3">
          <p>Found the {result.matches.length} closest problems I have solved.</p>
          <Button variant="outline" onClick={() => setShowMatches(true)}>
            Show them (spoilers)
          </Button>
        </section>
      )}

      {result && showMatches && (
        <section className="space-y-4">
          <h2 className="text-muted-foreground">
            Closest matches. Likely technique: {result.guess.techniques.join(", ")}
          </h2>
          {result.matches.map((solution) => (
            <SolutionCard key={solution.frontend_id} solution={solution} />
          ))}
        </section>
      )}
    </div>
  );
}
