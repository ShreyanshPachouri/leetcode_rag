EXAMPLES = [
    {
        "title": "Find All Lonely Numbers in the Array",
        "code": """class Solution {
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
}""",
        "summary": {
            "techniques": ["frequency counting", "hash map lookup"],
            "key_insight": "Whether a number qualifies depends only on its own count and whether its two neighbouring values exist. A frequency map answers each of these in O(1), so no sorting or rescanning is needed.",
            "signals": [
                "find elements that appear exactly once",
                "condition depends on whether nearby values (x - 1, x + 1) exist in the array",
                "order of elements does not matter",
            ],
            "approach": "Count every number in a HashMap. Then go through the keys and add k to the result if its count is 1 and neither k - 1 nor k + 1 is in the map.",
            "time": "O(n)",
            "space": "O(n)",
        },
    },
    {
        "title": "Valid Mountain Array",
        "code": """class Solution {
    public boolean validMountainArray(int[] arr) {
        if(arr.length < 3){
            return false;
        }

        int max = Integer.MIN_VALUE, maxIndex = 0;

        for(int i = 0; i < arr.length; i ++){
            if(arr[i] > max){
                max = arr[i];
                maxIndex = i;
            }
        }

        if(maxIndex == 0 || maxIndex == arr.length - 1){
            return false;
        }

        for(int i = 0; i < maxIndex; i ++){
            if(arr[i] >= arr[i + 1]){
                return false;
            }
        }

        for(int i = maxIndex; i < arr.length - 1; i ++){
            if(arr[i + 1] >= arr[i]){
                return false;
            }
        }

        if(arr[arr.length - 2] <= arr[arr.length - 1]){
            return false;
        }

        return true;
    }
}""",
        "summary": {
            "techniques": ["linear scan"],
            "key_insight": "The turning point must be the maximum element. Once it is fixed, the problem splits into two simple checks: strictly increasing before it and strictly decreasing after it.",
            "signals": [
                "check whether an array has a specific shape",
                "values strictly increase and then strictly decrease",
                "the turning point cannot be the first or last element",
            ],
            "approach": "Return false if there are fewer than 3 elements. Find the index of the maximum and return false if it is at either end. Then check that every element before it is smaller than the next, and every element after it is larger than the next.",
            "time": "O(n)",
            "space": "O(1)",
        },
    },
]