import { ChevronRight } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardAction,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import type { Difficulty, Solution } from "@/lib/types";

const DIFFICULTY_COLORS: Record<Difficulty, string> = {
  Easy: "bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300",
  Medium: "bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300",
  Hard: "bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-300",
};

function failedText(count: number) {
  if (count === 0) return "No failed attempts";
  return count === 1 ? "1 failed attempt" : `${count} failed attempts`;
}

export function SolutionCard({ solution }: { solution: Solution }) {
  const { title, tags, frontend_id, difficulty, failed_attempts, code, summary } = solution;

  return (
    <Card>
      <CardHeader>
        <CardTitle>
          {frontend_id}. {title}
        </CardTitle>
        <CardDescription>
          {failedText(failed_attempts)} · {tags.join(", ")}
        </CardDescription>
        <CardAction>
          <Badge className={DIFFICULTY_COLORS[difficulty]}>{difficulty}</Badge>
        </CardAction>
      </CardHeader>

      <CardContent className="space-y-3">
        <div className="flex flex-wrap gap-1.5">
          {summary.techniques.map((name) => (
            <Badge key={name} variant="secondary">
              {name}
            </Badge>
          ))}
        </div>

        <p className="leading-relaxed">{summary.key_insight}</p>

        <details className="group">
          <summary className="flex w-fit cursor-pointer list-none items-center gap-1 font-medium [&::-webkit-details-marker]:hidden">
            <ChevronRight className="size-4 transition-transform group-open:rotate-90" />
            My approach and code
          </summary>

          <div className="mt-3 space-y-3">
            <p className="leading-relaxed">{summary.approach}</p>
            <p className="text-muted-foreground">
              Time {summary.time} · Space {summary.space}
            </p>
            <pre className="max-h-96 overflow-auto rounded-lg bg-muted p-3 font-mono text-xs leading-relaxed">
              <code>{code}</code>
            </pre>
          </div>
        </details>
      </CardContent>
    </Card>
  );
}
