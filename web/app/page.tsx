import { SolutionCard } from "@/components/solution-card";
import type { Solution } from "@/lib/types";

// temporary: one made-up result, until the search tab calls the API
const SAMPLE: Solution = {
  title: "Find All Lonely Numbers in the Array",
  tags: ["Array", "Hash Table", "Counting"],
  frontend_id: "2150",
  difficulty: "Medium",
  failed_attempts: 3,
  code: `class Solution {
    public List<Integer> findLonely(int[] nums) {
        HashMap<Integer, Integer> map = new HashMap<>();
        List<Integer> list = new ArrayList<>();

        for(int num: nums){
            map.put(num, map.getOrDefault(num, 0) + 1);
        }

        for(int key: map.keySet()){
            if(map.get(key) == 1 && !map.containsKey(key + 1) && !map.containsKey(key - 1)){
                list.add(key);
            }
        }

        return list;
    }
}`,
  summary: {
    techniques: ["frequency counting", "hash map lookup"],
    key_insight:
      "Whether a number qualifies depends only on its own count and whether its two neighbouring values exist. A frequency map answers each of these in O(1).",
    signals: ["find elements that appear exactly once"],
    approach:
      "Count every number in a HashMap. Then add k to the result if its count is 1 and neither k - 1 nor k + 1 is in the map.",
    time: "O(n)",
    space: "O(n)",
  },
};

export default function Home() {
  return (
    <main className="mx-auto w-full max-w-3xl px-4 py-10">
      <SolutionCard solution={SAMPLE} />
    </main>
  );
}
