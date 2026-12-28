export type Difficulty = "Easy" | "Medium" | "Hard";

export type Solution = {
  title: string;
  tags: string[];
  frontend_id: string;
  difficulty: Difficulty;
  failed_attempts: number;
  code: string;
  summary: {
    techniques: string[];
    key_insight: string;
    signals: string[];
    approach: string;
    time: string;
    space: string;
  };
};

export type SimilarResult = {
  guess: { techniques: string[]; key_insight: string; signals: string[] };
  matches: Solution[];
};

export type Hints = {
  nudge: string;
  past_problem: number | null; // a number here, but frontend_id is a string
  past_work: string;
  key_idea: string;
  plan: string[];
};
