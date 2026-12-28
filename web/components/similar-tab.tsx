"use client";

import { useState, type FormEvent } from "react";

import { HintSteps } from "@/components/hint-steps";
import { SolutionCard } from "@/components/solution-card";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { Textarea } from "@/components/ui/textarea";
import { findSimilar } from "@/lib/api";
import type { SimilarResult, Solution } from "@/lib/types";

const MIN_LENGTH = 100; // the API's limits
const MAX_LENGTH = 10_000;

type Props = { statement: string; onStatementChange: (text: string) => void };

// true when the first line is the title, like "787. Cheapest Flights Within K Stops"
function startsWithTitle(statement: string, { title }: Solution) {
  const firstLine = statement.trim().split("\n")[0];
  return firstLine.replace(/^\d+\.\s*/, "").trim().toLowerCase() === title.toLowerCase();
}

export function SimilarTab({ statement, onStatementChange }: Props) {
  // the statement is saved with its result, so an edited one can't show old matches
  const [saved, setSaved] = useState<(SimilarResult & { statement: string }) | null>(null);
  const [showMatches, setShowMatches] = useState(false);
  const [confirmed, setConfirmed] = useState(false); // "yes, mine is the closest match"
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const length = statement.trim().length;
  const validLength = length >= MIN_LENGTH && length <= MAX_LENGTH;
  const result = saved?.statement === statement ? saved : null;

  const closest = result?.matches[0];
  const solved =
    result?.matches.find((match) => startsWithTitle(statement, match)) ??
    (confirmed ? closest : undefined);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError("");
    setSaved(null);
    setShowMatches(false);
    setConfirmed(false);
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

      {result && (
        <section className="space-y-4">
          <p>
            {solved
              ? `I have already solved this one: ${solved.frontend_id}. ${solved.title}. The hints use my other problems.`
              : `Found the ${result.matches.length} closest problems I have solved.`}
          </p>

          {!solved && closest && (
            <div className="flex flex-wrap items-center gap-2 text-muted-foreground">
              Is yours {closest.frontend_id}. {closest.title}?
              <Button variant="outline" size="sm" onClick={() => setConfirmed(true)}>
                Yes, leave it out of the hints
              </Button>
            </div>
          )}

          {/* a problem I already solved would give its own answer away in the hints.
              the key makes the hints start over when that problem is left out */}
          <HintSteps
            key={solved?.frontend_id}
            statement={statement}
            matches={result.matches.filter((match) => match !== solved)}
          />

          {!showMatches && (
            <Button variant="outline" onClick={() => setShowMatches(true)}>
              {solved ? "Show my solution and similar ones (spoilers)" : "Show them (spoilers)"}
            </Button>
          )}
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
