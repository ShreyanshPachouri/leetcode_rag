import type { Difficulty, Hints, SimilarResult, Solution } from "@/lib/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL;

// every call goes through here, so errors are handled in one place
async function request<T>(path: string, options?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_URL}${path}`, options);
  } catch {
    throw new Error("Can't reach the server. Please try again in a minute.");
  }

  if (response.ok) return response.json();

  // detail is text for 429 and 503, but a list for 422
  const body = await response.json().catch(() => null);
  throw new Error(
    typeof body?.detail === "string" ? body.detail : "Something went wrong. Please try again."
  );
}

export type Filters = {
  difficulty: Difficulty | null;
  tag: string | null;
  struggled: boolean;
  text: string;
};

export function searchSolutions(filters: Filters) {
  const params = new URLSearchParams();
  if (filters.difficulty) params.set("difficulty", filters.difficulty);
  if (filters.tag) params.set("tag", filters.tag);
  if (filters.struggled) params.set("min_failed", "3");
  if (filters.text.trim()) params.set("text", filters.text.trim());

  return request<Solution[]>(`/solutions?${params}`);
}

export function findSimilar(statement: string) {
  return request<SimilarResult>("/similar", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ statement }),
  });
}

export function getHints(statement: string, numbers: string[]) {
  return request<Hints>("/hints", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ statement, numbers }),
  });
}
