EXAMPLES = [
    {
        "title": "Find All Lonely Numbers in the Array",
        "statement": "You are given an integer array nums. Call a number lonely if it occurs a single time and neither the number one below it nor the number one above it is in the array. Return every lonely number, in any order. Limits: up to 100,000 elements, values from 0 to 1,000,000.",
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
        "statement": "Given an integer array arr, decide whether it is a mountain. A mountain has at least 3 elements, climbs strictly up to some peak that is not at either end, and then goes strictly down to the last element. Limits: up to 10,000 elements.",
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
    {
        "title": "Number of Islands",
        "statement": "You get an m x n grid of characters, '1' for land and '0' for water. An island is a set of land cells joined horizontally or vertically, surrounded by water. Return how many islands the grid has. Limits: m and n up to 300.",
        "code": """class Solution {
    public int numIslands(char[][] grid) {
        int m = grid.length, n = grid[0].length, count = 0;
        boolean[][] visited = new boolean[m][n];

        for(int i = 0; i < m; i ++){
            for(int j = 0; j < n; j ++){
                if(!visited[i][j] && grid[i][j] == '1'){
                    count ++;
                    bfs(grid, visited, i, j);
                }
            }
        }

        return count;
    }

    private void bfs(char[][] grid, boolean[][] visited, int row, int column){
        Queue<int[]> queue = new LinkedList<>();
        int[][] directions = new int[][]{{0, 1}, {0, -1}, {1, 0}, {-1, 0}};

        queue.add(new int[]{row, column});
        visited[row][column] = true;

        while(!queue.isEmpty()){
            int[] popped = queue.poll();
            int x = popped[0], y = popped[1];

            for(int[] direction: directions){
                int newX = x + direction[0], newY = y + direction[1];

                if(newX >= 0 && newX < grid.length && newY >= 0 && newY < grid[0].length && !visited[newX][newY] && grid[newX][newY] == '1'){
                    queue.add(new int[]{newX, newY});
                    visited[newX][newY] = true;
                }
            }
        }
    }
}""",
        "summary": {
            "techniques": ["graph bfs"],
            "key_insight": "Every cell in a group can be reached from any other cell in it. So exploring fully from one unvisited cell marks its whole group, and the number of explorations started equals the number of groups.",
            "signals": [
                "2D grid where each cell is one of two types",
                "count the separate groups of touching cells",
                "cells connect only horizontally and vertically",
            ],
            "approach": "Go through every cell. When an unvisited '1' is found, increase the count and run a queue-based BFS in 4 directions that marks every connected '1' as visited.",
            "time": "O(m * n)",
            "space": "O(m * n)",
        },
    },
]
