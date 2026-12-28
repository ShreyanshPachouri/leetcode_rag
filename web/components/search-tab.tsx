"use client";

import { useState, type ClipboardEvent, type FormEvent } from "react";

import { SolutionCard } from "@/components/solution-card";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";
import { searchSolutions, type Filters } from "@/lib/api";
import { TAGS } from "@/lib/tags";
import type { Difficulty, Solution } from "@/lib/types";

const MAX_TEXT = 300; // the API's limit
const ANY = "any"; // a Select item can't have an empty value

const NO_FILTERS: Filters = { difficulty: null, tag: null, struggled: false, text: "" };

type Results = { solutions: Solution[]; byText: boolean };

function heading({ solutions, byText }: Results) {
  if (solutions.length === 0) return "No solutions match these filters.";
  if (byText) return "Closest matches";
  if (solutions.length === 20) return "Top 20, most failed attempts first";
  return `${solutions.length} found, most failed attempts first`;
}

export function SearchTab({ onFullProblem }: { onFullProblem: (text: string) => void }) {
  const [filters, setFilters] = useState(NO_FILTERS);
  const [results, setResults] = useState<Results | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const tooLong = filters.text.trim().length > MAX_TEXT;

  function change(changes: Partial<Filters>) {
    setFilters((current) => ({ ...current, ...changes }));
  }

  // a one-line input drops line breaks, so keep a pasted problem as it was copied
  function handlePaste(event: ClipboardEvent<HTMLInputElement>) {
    const pasted = event.clipboardData.getData("text");
    if (pasted.trim().length <= MAX_TEXT) return;
    event.preventDefault();
    change({ text: pasted });
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError("");
    setResults(null);
    try {
      const solutions = await searchSolutions(filters);
      setResults({ solutions, byText: filters.text.trim() !== "" });
    } catch (error) {
      setError((error as Error).message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <form onSubmit={handleSubmit} className="space-y-3">
        <div className="flex gap-2">
          <Input
            aria-label="Search text"
            placeholder="Optional: shortest path with a limit on stops"
            value={filters.text}
            onChange={(event) => change({ text: event.target.value })}
            onPaste={handlePaste}
          />
          <Button type="submit" disabled={loading || tooLong}>
            Search
          </Button>
        </div>

        {tooLong && (
          <div className="flex flex-wrap items-center gap-2 text-sm">
            This looks like a full problem.
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={() => {
                onFullProblem(filters.text);
                change({ text: "" });
              }}
            >
              Find similar problems instead
            </Button>
          </div>
        )}

        <div className="flex flex-wrap items-center gap-3">
          <Select
            value={filters.difficulty ?? ANY}
            onValueChange={(value) =>
              change({ difficulty: value === ANY ? null : (value as Difficulty) })
            }
          >
            <SelectTrigger aria-label="Difficulty" className="w-36">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value={ANY}>Any difficulty</SelectItem>
              <SelectItem value="Easy">Easy</SelectItem>
              <SelectItem value="Medium">Medium</SelectItem>
              <SelectItem value="Hard">Hard</SelectItem>
            </SelectContent>
          </Select>

          <Select
            value={filters.tag ?? ANY}
            onValueChange={(value) => change({ tag: value === ANY ? null : value })}
          >
            <SelectTrigger aria-label="Tag" className="w-52">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value={ANY}>Any tag</SelectItem>
              {TAGS.map((tag) => (
                <SelectItem key={tag} value={tag}>
                  {tag}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>

          <label className="flex items-center gap-2 text-sm">
            <Checkbox
              checked={filters.struggled}
              onCheckedChange={(checked) => change({ struggled: checked === true })}
            />
            I struggled (3+ failed attempts)
          </label>
        </div>
      </form>

      {loading && (
        <div className="space-y-4">
          <p className="text-sm text-muted-foreground">
            Searching... The first search can take about a minute if the server was asleep.
          </p>
          <Skeleton className="h-40 rounded-xl" />
          <Skeleton className="h-40 rounded-xl" />
        </div>
      )}

      {error && (
        <p role="alert" className="text-sm text-destructive">
          {error}
        </p>
      )}

      {results && (
        <section className="space-y-4">
          <h2 className="text-sm text-muted-foreground">{heading(results)}</h2>
          {results.solutions.map((solution) => (
            <SolutionCard key={solution.frontend_id} solution={solution} />
          ))}
        </section>
      )}
    </div>
  );
}
