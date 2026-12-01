## Arrays & Strings

### Key Concepts
- **Prefix Sum**: Pre-compute cumulative sums to answer range queries in O(1)
- **Two Pointers**: Use left/right pointers to avoid nested loops → O(n) instead of O(n²)
- **Sliding Window**: Maintain a window of elements; expand/shrink based on condition
- **Kadane's Algorithm**: Max subarray — track current and global max

### Pattern Templates

#### Prefix Sum
```cpp
vector<int> prefix(n+1, 0);
for(int i = 0; i < n; i++) prefix[i+1] = prefix[i] + arr[i];
// Sum from l to r (0-indexed): prefix[r+1] - prefix[l]
```

#### Two Pointers (sorted array)
```cpp
int l = 0, r = n-1;
while(l < r) {
    int sum = arr[l] + arr[r];
    if(sum == target) { /* found */ l++; r--; }
    else if(sum < target) l++;
    else r--;
}
```

#### Sliding Window (variable size)
```cpp
int l = 0, maxLen = 0;
unordered_map<char, int> freq;
for(int r = 0; r < n; r++) {
    freq[s[r]]++;
    while(/* window invalid condition */) {
        freq[s[l]]--;
        if(freq[s[l]] == 0) freq.erase(s[l]);
        l++;
    }
    maxLen = max(maxLen, r - l + 1);
}
```

#### Kadane's Algorithm
```cpp
int maxSum = arr[0], curr = arr[0];
for(int i = 1; i < n; i++) {
    curr = max(arr[i], curr + arr[i]);
    maxSum = max(maxSum, curr);
}
```

### Must-Know Problems

| Problem | Difficulty | Link |
|---|---|---|
| Maximum Subarray (Kadane's) | Medium | [LC 53](https://leetcode.com/problems/maximum-subarray/) |
| Best Time to Buy/Sell Stock | Easy | [LC 121](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/) |
| Two Sum | Easy | [LC 1](https://leetcode.com/problems/two-sum/) |
| Container With Most Water | Medium | [LC 11](https://leetcode.com/problems/container-with-most-water/) |
| Longest Substring Without Repeating | Medium | [LC 3](https://leetcode.com/problems/longest-substring-without-repeating-characters/) |
| Subarray Sum Equals K | Medium | [LC 560](https://leetcode.com/problems/subarray-sum-equals-k/) |
| Minimum Window Substring | Hard | [LC 76](https://leetcode.com/problems/minimum-window-substring/) |
| Trapping Rain Water | Hard | [LC 42](https://leetcode.com/problems/trapping-rain-water/) |
| Product of Array Except Self | Medium | [LC 238](https://leetcode.com/problems/product-of-array-except-self/) |
| 3Sum | Medium | [LC 15](https://leetcode.com/problems/3sum/) |
| Rotate Array | Medium | [LC 189](https://leetcode.com/problems/rotate-array/) |
| Next Permutation | Medium | [LC 31](https://leetcode.com/problems/next-permutation/) |

---

## Binary Search

### Key Concepts
- Use on **sorted/monotonic** data — but also applies to "search space" problems
- Always define what `low` and `high` represent
- **3 Templates**:
  1. Exact match search
  2. Lower bound (first position ≥ target)
  3. Upper bound (first position > target)
- **"Minimize the Maximum" / "Maximize the Minimum"** — Binary search on answer

### Pattern Templates

#### Standard Binary Search
```cpp
int lo = 0, hi = n - 1;
while(lo <= hi) {
    int mid = lo + (hi - lo) / 2;  // avoid overflow
    if(arr[mid] == target) return mid;
    else if(arr[mid] < target) lo = mid + 1;
    else hi = mid - 1;
}
return -1;
```

#### Lower Bound (first index ≥ target)
```cpp
int lo = 0, hi = n;
while(lo < hi) {
    int mid = lo + (hi - lo) / 2;
    if(arr[mid] < target) lo = mid + 1;
    else hi = mid;
}
return lo;  // lo == hi = answer
```

#### Binary Search on Answer
```cpp
// "Can we achieve answer `mid`?" → boolean check
int lo = minPossible, hi = maxPossible;
while(lo < hi) {
    int mid = lo + (hi - lo) / 2;
    if(canAchieve(mid)) hi = mid;   // minimize
    else lo = mid + 1;
}
return lo;
```

### Must-Know Problems

| Problem | Difficulty | Link |
|---|---|---|
| Binary Search | Easy | [LC 704](https://leetcode.com/problems/binary-search/) |
| Search in Rotated Sorted Array | Medium | [LC 33](https://leetcode.com/problems/search-in-rotated-sorted-array/) |
| Find Minimum in Rotated Array | Medium | [LC 153](https://leetcode.com/problems/find-minimum-in-rotated-sorted-array/) |
| Koko Eating Bananas | Medium | [LC 875](https://leetcode.com/problems/koko-eating-bananas/) |
| Capacity To Ship Packages | Medium | [LC 1011](https://leetcode.com/problems/capacity-to-ship-packages-within-d-days/) |
| Median of Two Sorted Arrays | Hard | [LC 4](https://leetcode.com/problems/median-of-two-sorted-arrays/) |
| Aggressive Cows | Medium | [GFG](https://www.geeksforgeeks.org/aggressive-cows/) |
| Find Peak Element | Medium | [LC 162](https://leetcode.com/problems/find-peak-element/) |
| Search a 2D Matrix | Medium | [LC 74](https://leetcode.com/problems/search-a-2d-matrix/) |

---

## Linked Lists

### Key Concepts
- **Fast & Slow Pointers (Floyd's)**: Detect cycle, find middle, find cycle start
- **Reverse**: Iterative with 3 pointers (prev, curr, next)
- **Merge**: Two sorted lists recursively or iteratively
- Always handle **edge cases**: empty list, single node, even/odd length

### Pattern Templates

#### Reverse a Linked List
```cpp
ListNode* reverse(ListNode* head) {
    ListNode *prev = nullptr, *curr = head;
    while(curr) {
        ListNode* next = curr->next;
        curr->next = prev;
        prev = curr;
        curr = next;
    }
    return prev;
}
```

#### Fast & Slow Pointer (detect cycle)
```cpp
ListNode* slow = head, *fast = head;
while(fast && fast->next) {
    slow = slow->next;
    fast = fast->next->next;
    if(slow == fast) return true;  // cycle exists
}
return false;
```

#### Find Middle
```cpp
ListNode* slow = head, *fast = head;
while(fast->next && fast->next->next) {
    slow = slow->next;
    fast = fast->next->next;
}
return slow;  // middle node
```

### Must-Know Problems

| Problem | Difficulty | Link |
|---|---|---|
| Reverse Linked List | Easy | [LC 206](https://leetcode.com/problems/reverse-linked-list/) |
| Merge Two Sorted Lists | Easy | [LC 21](https://leetcode.com/problems/merge-two-sorted-lists/) |
| Linked List Cycle | Easy | [LC 141](https://leetcode.com/problems/linked-list-cycle/) |
| Middle of Linked List | Easy | [LC 876](https://leetcode.com/problems/middle-of-the-linked-list/) |
| Remove Nth Node From End | Medium | [LC 19](https://leetcode.com/problems/remove-nth-node-from-end-of-list/) |
| Reorder List | Medium | [LC 143](https://leetcode.com/problems/reorder-list/) |
| Add Two Numbers | Medium | [LC 2](https://leetcode.com/problems/add-two-numbers/) |
| LRU Cache | Medium | [LC 146](https://leetcode.com/problems/lru-cache/) |
| Copy List with Random Pointer | Medium | [LC 138](https://leetcode.com/problems/copy-list-with-random-pointer/) |
| Merge K Sorted Lists | Hard | [LC 23](https://leetcode.com/problems/merge-k-sorted-lists/) |
| Reverse Nodes in k-Group | Hard | [LC 25](https://leetcode.com/problems/reverse-nodes-in-k-group/) |

---

## Stacks & Queues

### Key Concepts
- **Monotonic Stack**: Maintains increasing/decreasing order → solves "next greater/smaller element"
- **Min Stack**: Track minimum with auxiliary stack
- **Deque for Sliding Window Maximum**: O(n) solution
- Expression evaluation, bracket matching

### Pattern Templates

#### Monotonic Stack (Next Greater Element)
```cpp
vector<int> nge(n, -1);
stack<int> st;  // stores indices
for(int i = 0; i < n; i++) {
    while(!st.empty() && arr[st.top()] < arr[i]) {
        nge[st.top()] = arr[i];
        st.pop();
    }
    st.push(i);
}
```

#### Largest Rectangle in Histogram
```cpp
stack<int> st;
int maxArea = 0;
for(int i = 0; i <= n; i++) {
    int h = (i == n) ? 0 : heights[i];
    while(!st.empty() && heights[st.top()] > h) {
        int height = heights[st.top()]; st.pop();
        int width = st.empty() ? i : i - st.top() - 1;
        maxArea = max(maxArea, height * width);
    }
    st.push(i);
}
```

#### Sliding Window Maximum (Deque)
```cpp
deque<int> dq;  // stores indices, front = max
vector<int> result;
for(int i = 0; i < n; i++) {
    while(!dq.empty() && dq.front() < i - k + 1) dq.pop_front();
    while(!dq.empty() && nums[dq.back()] < nums[i]) dq.pop_back();
    dq.push_back(i);
    if(i >= k - 1) result.push_back(nums[dq.front()]);
}
```

### Must-Know Problems

| Problem | Difficulty | Link |
|---|---|---|
| Valid Parentheses | Easy | [LC 20](https://leetcode.com/problems/valid-parentheses/) |
| Min Stack | Medium | [LC 155](https://leetcode.com/problems/min-stack/) |
| Daily Temperatures (Mono Stack) | Medium | [LC 739](https://leetcode.com/problems/daily-temperatures/) |
| Next Greater Element | Medium | [LC 496](https://leetcode.com/problems/next-greater-element-i/) |
| Largest Rectangle in Histogram | Hard | [LC 84](https://leetcode.com/problems/largest-rectangle-in-histogram/) |
| Sliding Window Maximum | Hard | [LC 239](https://leetcode.com/problems/sliding-window-maximum/) |
| Evaluate Reverse Polish Notation | Medium | [LC 150](https://leetcode.com/problems/evaluate-reverse-polish-notation/) |
| Decode String | Medium | [LC 394](https://leetcode.com/problems/decode-string/) |
| Stock Span Problem | Medium | [GFG](https://www.geeksforgeeks.org/the-stock-span-problem/) |

---

## Trees

### Key Concepts
- **4 Traversals**: Preorder, Inorder, Postorder (DFS), Level Order (BFS)
- **Height/Depth**: Recursive height computation
- **LCA**: Lowest Common Ancestor — classic interview problem
- **BST Properties**: Left < Root < Right; Inorder = sorted
- **Path Problems**: Max path sum, root-to-leaf paths

### Pattern Templates

#### Iterative Inorder (BST)
```cpp
stack<TreeNode*> st;
TreeNode* curr = root;
while(curr || !st.empty()) {
    while(curr) { st.push(curr); curr = curr->left; }
    curr = st.top(); st.pop();
    // process curr
    curr = curr->right;
}
```

#### Level Order BFS
```cpp
queue<TreeNode*> q;
q.push(root);
while(!q.empty()) {
    int sz = q.size();
    vector<int> level;
    for(int i = 0; i < sz; i++) {
        auto node = q.front(); q.pop();
        level.push_back(node->val);
        if(node->left) q.push(node->left);
        if(node->right) q.push(node->right);
    }
    result.push_back(level);
}
```

#### LCA (Binary Tree)
```cpp
TreeNode* lca(TreeNode* root, TreeNode* p, TreeNode* q) {
    if(!root || root == p || root == q) return root;
    auto left = lca(root->left, p, q);
    auto right = lca(root->right, p, q);
    if(left && right) return root;  // p and q on different sides
    return left ? left : right;
}
```

#### Diameter of Tree
```cpp
int diameter = 0;
function<int(TreeNode*)> height = [&](TreeNode* node) -> int {
    if(!node) return 0;
    int l = height(node->left), r = height(node->right);
    diameter = max(diameter, l + r);
    return 1 + max(l, r);
};
height(root);
```

### Must-Know Problems

| Problem | Difficulty | Link |
|---|---|---|
| Inorder / Preorder / Postorder Traversal | Easy | [LC 94](https://leetcode.com/problems/binary-tree-inorder-traversal/) |
| Level Order Traversal | Medium | [LC 102](https://leetcode.com/problems/binary-tree-level-order-traversal/) |
| Maximum Depth of Binary Tree | Easy | [LC 104](https://leetcode.com/problems/maximum-depth-of-binary-tree/) |
| Diameter of Binary Tree | Easy | [LC 543](https://leetcode.com/problems/diameter-of-binary-tree/) |
| Balanced Binary Tree | Easy | [LC 110](https://leetcode.com/problems/balanced-binary-tree/) |
| Same Tree | Easy | [LC 100](https://leetcode.com/problems/same-tree/) |
| Lowest Common Ancestor | Medium | [LC 236](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/) |
| Binary Tree Maximum Path Sum | Hard | [LC 124](https://leetcode.com/problems/binary-tree-maximum-path-sum/) |
| Serialize and Deserialize BT | Hard | [LC 297](https://leetcode.com/problems/serialize-and-deserialize-binary-tree/) |
| Validate BST | Medium | [LC 98](https://leetcode.com/problems/validate-binary-search-tree/) |
| Kth Smallest in BST | Medium | [LC 230](https://leetcode.com/problems/kth-smallest-element-in-a-bst/) |
| Construct BT from Preorder+Inorder | Medium | [LC 105](https://leetcode.com/problems/construct-binary-tree-from-preorder-and-inorder-traversal/) |
| Right Side View | Medium | [LC 199](https://leetcode.com/problems/binary-tree-right-side-view/) |
| Zigzag Level Order | Medium | [LC 103](https://leetcode.com/problems/binary-tree-zigzag-level-order-traversal/) |

---

## Heaps / Priority Queue

### Key Concepts
- **Min-Heap**: Root = smallest. `priority_queue<int, vector<int>, greater<int>>`
- **Max-Heap**: Root = largest. `priority_queue<int>` (default)
- **K-th element patterns**: Use heap of size K
- **Top K elements, K closest, K most frequent** — all use heaps
- **Merge K sorted**: Use min-heap with (value, list_index)

### Pattern Templates

#### K Largest Elements
```cpp
priority_queue<int, vector<int>, greater<int>> minHeap;  // size K min-heap
for(int x : nums) {
    minHeap.push(x);
    if(minHeap.size() > k) minHeap.pop();
}
// minHeap.top() = Kth largest
```

#### K Most Frequent Elements
```cpp
unordered_map<int,int> freq;
for(int x : nums) freq[x]++;
priority_queue<pair<int,int>, vector<pair<int,int>>, greater<>> pq;
for(auto& [val, cnt] : freq) {
    pq.push({cnt, val});
    if(pq.size() > k) pq.pop();
}
```

#### Median from Data Stream
```cpp
priority_queue<int> maxH;                          // lower half
priority_queue<int, vector<int>, greater<int>> minH; // upper half
void addNum(int num) {
    maxH.push(num);
    minH.push(maxH.top()); maxH.pop();
    if(minH.size() > maxH.size()) { maxH.push(minH.top()); minH.pop(); }
}
double findMedian() {
    if(maxH.size() > minH.size()) return maxH.top();
    return (maxH.top() + minH.top()) / 2.0;
}
```

### Must-Know Problems

| Problem | Difficulty | Link |
|---|---|---|
| Kth Largest Element in Array | Medium | [LC 215](https://leetcode.com/problems/kth-largest-element-in-an-array/) |
| Top K Frequent Elements | Medium | [LC 347](https://leetcode.com/problems/top-k-frequent-elements/) |
| K Closest Points to Origin | Medium | [LC 973](https://leetcode.com/problems/k-closest-points-to-origin/) |
| Find Median from Data Stream | Hard | [LC 295](https://leetcode.com/problems/find-median-from-data-stream/) |
| Merge K Sorted Lists | Hard | [LC 23](https://leetcode.com/problems/merge-k-sorted-lists/) |
| Task Scheduler | Medium | [LC 621](https://leetcode.com/problems/task-scheduler/) |
| Reorganize String | Medium | [LC 767](https://leetcode.com/problems/reorganize-string/) |

---

## Graphs

### Key Concepts
- **Representation**: Adjacency list (most common), adjacency matrix
- **BFS**: Shortest path in unweighted graph, level-by-level traversal
- **DFS**: Cycle detection, connected components, topological sort
- **Dijkstra**: Shortest path in weighted graph (non-negative weights)
- **Topological Sort**: BFS (Kahn's) or DFS — for DAGs
- **Union-Find (DSU)**: Detect cycle, connected components, MST
- **Bellman-Ford**: Handles negative weights, detects negative cycles

### Pattern Templates

#### BFS (Shortest Path)
```cpp
vector<int> dist(n, INT_MAX);
queue<int> q;
dist[src] = 0; q.push(src);
while(!q.empty()) {
    int u = q.front(); q.pop();
    for(int v : adj[u]) {
        if(dist[v] == INT_MAX) {
            dist[v] = dist[u] + 1;
            q.push(v);
        }
    }
}
```

#### DFS (Cycle Detection - Undirected)
```cpp
bool dfs(int u, int parent, vector<vector<int>>& adj, vector<bool>& vis) {
    vis[u] = true;
    for(int v : adj[u]) {
        if(!vis[v]) { if(dfs(v, u, adj, vis)) return true; }
        else if(v != parent) return true;  // back edge = cycle
    }
    return false;
}
```

#### Dijkstra
```cpp
vector<int> dist(n, INT_MAX);
priority_queue<pair<int,int>, vector<pair<int,int>>, greater<>> pq;
dist[src] = 0; pq.push({0, src});
while(!pq.empty()) {
    auto [d, u] = pq.top(); pq.pop();
    if(d > dist[u]) continue;  // stale entry
    for(auto [v, w] : adj[u]) {
        if(dist[u] + w < dist[v]) {
            dist[v] = dist[u] + w;
            pq.push({dist[v], v});
        }
    }
}
```

#### Topological Sort — Kahn's BFS
```cpp
vector<int> indegree(n, 0);
for(int u = 0; u < n; u++)
    for(int v : adj[u]) indegree[v]++;
queue<int> q;
for(int i = 0; i < n; i++) if(!indegree[i]) q.push(i);
vector<int> topo;
while(!q.empty()) {
    int u = q.front(); q.pop();
    topo.push_back(u);
    for(int v : adj[u]) if(--indegree[v] == 0) q.push(v);
}
// if topo.size() != n → cycle exists
```

#### Union-Find (DSU)
```cpp
vector<int> parent, rank_;
void init(int n) { parent.resize(n); iota(parent.begin(), parent.end(), 0); rank_.resize(n, 0); }
int find(int x) { return parent[x] == x ? x : parent[x] = find(parent[x]); }
bool unite(int x, int y) {
    x = find(x); y = find(y);
    if(x == y) return false;
    if(rank_[x] < rank_[y]) swap(x, y);
    parent[y] = x;
    if(rank_[x] == rank_[y]) rank_[x]++;
    return true;
}
```

### Must-Know Problems

| Problem | Difficulty | Link |
|---|---|---|
| Number of Islands | Medium | [LC 200](https://leetcode.com/problems/number-of-islands/) |
| Clone Graph | Medium | [LC 133](https://leetcode.com/problems/clone-graph/) |
| Course Schedule (Topo Sort) | Medium | [LC 207](https://leetcode.com/problems/course-schedule/) |
| Course Schedule II | Medium | [LC 210](https://leetcode.com/problems/course-schedule-ii/) |
| Pacific Atlantic Water Flow | Medium | [LC 417](https://leetcode.com/problems/pacific-atlantic-water-flow/) |
| Rotting Oranges (Multi-source BFS) | Medium | [LC 994](https://leetcode.com/problems/rotting-oranges/) |
| Word Ladder | Hard | [LC 127](https://leetcode.com/problems/word-ladder/) |
| Network Delay Time (Dijkstra) | Medium | [LC 743](https://leetcode.com/problems/network-delay-time/) |
| Cheapest Flights K Stops | Medium | [LC 787](https://leetcode.com/problems/cheapest-flights-within-k-stops/) |
| Redundant Connection (DSU) | Medium | [LC 684](https://leetcode.com/problems/redundant-connection/) |
| Number of Connected Components | Medium | [LC 323](https://leetcode.com/problems/number-of-connected-components-in-an-undirected-graph/) |
| Bipartite Graph Check | Medium | [LC 785](https://leetcode.com/problems/is-graph-bipartite/) |
| Alien Dictionary | Hard | [GFG](https://www.geeksforgeeks.org/given-sorted-dictionary-find-precedence-characters/) |
| Accounts Merge (DSU) | Medium | [LC 721](https://leetcode.com/problems/accounts-merge/) |

---

## Dynamic Programming

### Key Concepts
- **Identify**: Optimal substructure + overlapping subproblems
- **Approach**: Top-down (memoization) OR Bottom-up (tabulation)
- **State Design**: What parameters define a unique subproblem?
- **Classic Patterns**:
  - 1D DP: Fibonacci, Climbing Stairs, House Robber
  - 2D DP: Grid paths, Edit Distance, LCS
  - Knapsack: 0/1, Unbounded, Bounded
  - Interval DP: Burst Balloons, Matrix Chain
  - String DP: Palindrome, LCS, Edit Distance
  - DP on Trees, DP with Bitmask (advanced)

### Pattern Templates

#### 0/1 Knapsack
```cpp
// dp[i][w] = max value using first i items with capacity w
vector<vector<int>> dp(n+1, vector<int>(W+1, 0));
for(int i = 1; i <= n; i++) {
    for(int w = 0; w <= W; w++) {
        dp[i][w] = dp[i-1][w];  // don't take item i
        if(wt[i-1] <= w)
            dp[i][w] = max(dp[i][w], dp[i-1][w-wt[i-1]] + val[i-1]);
    }
}
```

#### Longest Common Subsequence
```cpp
vector<vector<int>> dp(m+1, vector<int>(n+1, 0));
for(int i = 1; i <= m; i++) {
    for(int j = 1; j <= n; j++) {
        if(s[i-1] == t[j-1]) dp[i][j] = 1 + dp[i-1][j-1];
        else dp[i][j] = max(dp[i-1][j], dp[i][j-1]);
    }
}
```

#### Longest Increasing Subsequence (O(n log n))
```cpp
vector<int> tails;
for(int x : nums) {
    auto it = lower_bound(tails.begin(), tails.end(), x);
    if(it == tails.end()) tails.push_back(x);
    else *it = x;
}
return tails.size();
```

#### Coin Change (Unbounded Knapsack)
```cpp
vector<int> dp(amount+1, INT_MAX);
dp[0] = 0;
for(int i = 1; i <= amount; i++) {
    for(int coin : coins) {
        if(coin <= i && dp[i-coin] != INT_MAX)
            dp[i] = min(dp[i], dp[i-coin] + 1);
    }
}
```

#### Edit Distance
```cpp
vector<vector<int>> dp(m+1, vector<int>(n+1, 0));
for(int i = 0; i <= m; i++) dp[i][0] = i;
for(int j = 0; j <= n; j++) dp[0][j] = j;
for(int i = 1; i <= m; i++) {
    for(int j = 1; j <= n; j++) {
        if(word1[i-1] == word2[j-1]) dp[i][j] = dp[i-1][j-1];
        else dp[i][j] = 1 + min({dp[i-1][j-1], dp[i-1][j], dp[i][j-1]});
    }
}
```

### Must-Know Problems

| Problem | Difficulty | Link |
|---|---|---|
| Climbing Stairs | Easy | [LC 70](https://leetcode.com/problems/climbing-stairs/) |
| House Robber | Medium | [LC 198](https://leetcode.com/problems/house-robber/) |
| House Robber II (circular) | Medium | [LC 213](https://leetcode.com/problems/house-robber-ii/) |
| Coin Change | Medium | [LC 322](https://leetcode.com/problems/coin-change/) |
| Longest Increasing Subsequence | Medium | [LC 300](https://leetcode.com/problems/longest-increasing-subsequence/) |
| Longest Common Subsequence | Medium | [LC 1143](https://leetcode.com/problems/longest-common-subsequence/) |
| Edit Distance | Hard | [LC 72](https://leetcode.com/problems/edit-distance/) |
| 0/1 Knapsack | Medium | [GFG](https://www.geeksforgeeks.org/0-1-knapsack-problem-dp-10/) |
| Partition Equal Subset Sum | Medium | [LC 416](https://leetcode.com/problems/partition-equal-subset-sum/) |
| Word Break | Medium | [LC 139](https://leetcode.com/problems/word-break/) |
| Unique Paths | Medium | [LC 62](https://leetcode.com/problems/unique-paths/) |
| Minimum Path Sum (Grid) | Medium | [LC 64](https://leetcode.com/problems/minimum-path-sum/) |
| Burst Balloons | Hard | [LC 312](https://leetcode.com/problems/burst-balloons/) |
| Maximum Product Subarray | Medium | [LC 152](https://leetcode.com/problems/maximum-product-subarray/) |
| Palindromic Substrings | Medium | [LC 647](https://leetcode.com/problems/palindromic-substrings/) |
| Longest Palindromic Subsequence | Medium | [LC 516](https://leetcode.com/problems/longest-palindromic-subsequence/) |
| Distinct Subsequences | Hard | [LC 115](https://leetcode.com/problems/distinct-subsequences/) |

---

## Backtracking

### Key Concepts
- **Template**: Choose → Explore → Unchoose
- Use for: Subsets, Permutations, Combinations, N-Queens, Sudoku
- Always think about: **pruning** (skip invalid branches early)
- Time complexity is usually exponential — that's expected for backtracking

### Pattern Template

#### General Backtracking Framework
```cpp
void backtrack(/* state */, /* choices */) {
    if(/* base condition */) {
        result.push_back(current);
        return;
    }
    for(/* each choice */) {
        if(/* choice is valid */) {
            current.push_back(choice);      // choose
            backtrack(/* updated state */);  // explore
            current.pop_back();              // unchoose
        }
    }
}
```

#### Subsets
```cpp
void backtrack(int start, vector<int>& curr, vector<int>& nums, vector<vector<int>>& res) {
    res.push_back(curr);
    for(int i = start; i < nums.size(); i++) {
        curr.push_back(nums[i]);
        backtrack(i+1, curr, nums, res);
        curr.pop_back();
    }
}
```

#### Permutations
```cpp
void backtrack(vector<int>& nums, vector<bool>& used, vector<int>& curr, vector<vector<int>>& res) {
    if(curr.size() == nums.size()) { res.push_back(curr); return; }
    for(int i = 0; i < nums.size(); i++) {
        if(used[i]) continue;
        used[i] = true; curr.push_back(nums[i]);
        backtrack(nums, used, curr, res);
        used[i] = false; curr.pop_back();
    }
}
```

### Must-Know Problems

| Problem | Difficulty | Link |
|---|---|---|
| Subsets | Medium | [LC 78](https://leetcode.com/problems/subsets/) |
| Subsets II (with duplicates) | Medium | [LC 90](https://leetcode.com/problems/subsets-ii/) |
| Permutations | Medium | [LC 46](https://leetcode.com/problems/permutations/) |
| Combination Sum | Medium | [LC 39](https://leetcode.com/problems/combination-sum/) |
| Combination Sum II | Medium | [LC 40](https://leetcode.com/problems/combination-sum-ii/) |
| N-Queens | Hard | [LC 51](https://leetcode.com/problems/n-queens/) |
| Sudoku Solver | Hard | [LC 37](https://leetcode.com/problems/sudoku-solver/) |
| Word Search | Medium | [LC 79](https://leetcode.com/problems/word-search/) |
| Palindrome Partitioning | Medium | [LC 131](https://leetcode.com/problems/palindrome-partitioning/) |
| Letter Combinations of Phone Number | Medium | [LC 17](https://leetcode.com/problems/letter-combinations-of-a-phone-number/) |

---

## Greedy

### Key Concepts
- Make the **locally optimal** choice at each step
- Prove correctness with exchange argument: "swapping can't improve the answer"
- Works for: Interval scheduling, activity selection, jump games
- Often combined with sorting

### Key Greedy Approaches

#### Interval Scheduling / Meeting Rooms
```cpp
// Sort by end time, greedily pick non-overlapping intervals
sort(intervals.begin(), intervals.end(), [](auto& a, auto& b){ return a[1] < b[1]; });
int count = 0, lastEnd = INT_MIN;
for(auto& iv : intervals) {
    if(iv[0] >= lastEnd) { count++; lastEnd = iv[1]; }
}
```

#### Jump Game
```cpp
int maxReach = 0;
for(int i = 0; i < n; i++) {
    if(i > maxReach) return false;  // can't reach i
    maxReach = max(maxReach, i + nums[i]);
}
return true;
```

#### Fractional Knapsack
```cpp
sort(items.begin(), items.end(), [](auto& a, auto& b){ return (double)a.v/a.w > (double)b.v/b.w; });
double total = 0;
for(auto& item : items) {
    if(cap >= item.w) { total += item.v; cap -= item.w; }
    else { total += (double)cap/item.w * item.v; break; }
}
```

### Must-Know Problems

| Problem | Difficulty | Link |
|---|---|---|
| Jump Game | Medium | [LC 55](https://leetcode.com/problems/jump-game/) |
| Jump Game II (min jumps) | Medium | [LC 45](https://leetcode.com/problems/jump-game-ii/) |
| Non-overlapping Intervals | Medium | [LC 435](https://leetcode.com/problems/non-overlapping-intervals/) |
| Meeting Rooms II | Medium | [LC 253](https://leetcode.com/problems/meeting-rooms-ii/) |
| Gas Station | Medium | [LC 134](https://leetcode.com/problems/gas-station/) |
| Assign Cookies | Easy | [LC 455](https://leetcode.com/problems/assign-cookies/) |
| Merge Intervals | Medium | [LC 56](https://leetcode.com/problems/merge-intervals/) |
| Minimum Number of Arrows | Medium | [LC 452](https://leetcode.com/problems/minimum-number-of-arrows-to-burst-balloons/) |
| Candy | Hard | [LC 135](https://leetcode.com/problems/candy/) |
| Activity Selection | Medium | [GFG](https://www.geeksforgeeks.org/activity-selection-problem-greedy-algo-1/) |

---

## Tries

### Key Concepts
- Tree of characters — each path from root to node represents a prefix
- **Insert, Search, StartsWith** — all O(L) where L = word length
- Used for: autocomplete, word search, prefix matching, XOR problems

### Pattern Template

#### Trie Implementation
```cpp
struct TrieNode {
    TrieNode* children[26] = {};
    bool isEnd = false;
};
struct Trie {
    TrieNode* root = new TrieNode();
    void insert(string& word) {
        auto node = root;
        for(char c : word) {
            if(!node->children[c-'a']) node->children[c-'a'] = new TrieNode();
            node = node->children[c-'a'];
        }
        node->isEnd = true;
    }
    bool search(string& word) {
        auto node = root;
        for(char c : word) {
            if(!node->children[c-'a']) return false;
            node = node->children[c-'a'];
        }
        return node->isEnd;
    }
    bool startsWith(string& prefix) {
        auto node = root;
        for(char c : prefix) {
            if(!node->children[c-'a']) return false;
            node = node->children[c-'a'];
        }
        return true;
    }
};
```

### Must-Know Problems

| Problem | Difficulty | Link |
|---|---|---|
| Implement Trie | Medium | [LC 208](https://leetcode.com/problems/implement-trie-prefix-tree/) |
| Add and Search Word | Medium | [LC 211](https://leetcode.com/problems/design-add-and-search-words-data-structure/) |
| Word Search II (Trie + Backtrack) | Hard | [LC 212](https://leetcode.com/problems/word-search-ii/) |
| Maximum XOR of Two Numbers (Trie) | Medium | [LC 421](https://leetcode.com/problems/maximum-xor-of-two-numbers-in-an-array/) |

---

## Bit Manipulation

### Key Concepts
- XOR: `a ^ a = 0`, `a ^ 0 = a` — finds unique elements
- Check bit: `(n >> i) & 1`
- Set bit: `n | (1 << i)`
- Clear bit: `n & ~(1 << i)`
- `n & (n-1)` — clears lowest set bit (count set bits, check power of 2)
- `n & (-n)` — isolates lowest set bit

### Pattern Templates

```cpp
// Count set bits
int countBits(int n) { int cnt = 0; while(n) { n &= n-1; cnt++; } return cnt; }

// Check power of 2
bool isPow2(int n) { return n > 0 && (n & (n-1)) == 0; }

// Find single number (all others appear twice)
int singleNum(vector<int>& nums) { int res = 0; for(int x : nums) res ^= x; return res; }

// All subsets using bitmask
for(int mask = 0; mask < (1 << n); mask++) {
    for(int i = 0; i < n; i++)
        if(mask & (1 << i)) /* include element i in subset */;
}
```

### Must-Know Problems

| Problem | Difficulty | Link |
|---|---|---|
| Single Number | Easy | [LC 136](https://leetcode.com/problems/single-number/) |
| Number of 1 Bits | Easy | [LC 191](https://leetcode.com/problems/number-of-1-bits/) |
| Counting Bits | Easy | [LC 338](https://leetcode.com/problems/counting-bits/) |
| Reverse Bits | Easy | [LC 190](https://leetcode.com/problems/reverse-bits/) |
| Missing Number | Easy | [LC 268](https://leetcode.com/problems/missing-number/) |
| Single Number III (two unique) | Medium | [LC 260](https://leetcode.com/problems/single-number-iii/) |
| Sum of Two Integers (no + op) | Medium | [LC 371](https://leetcode.com/problems/sum-of-two-integers/) |

---

## Hashing

### Key Concepts
- `unordered_map` for O(1) average lookup/insert
- Common patterns: frequency count, complement search, running sum/prefix hash
- **Subarray with sum K**: prefix sum + hash map
- **Two Sum variants**: store seen values in map

### Pattern Templates

#### Subarray Sum = K (Prefix Hash)
```cpp
unordered_map<int,int> prefixCount;
prefixCount[0] = 1;
int curr = 0, count = 0;
for(int x : nums) {
    curr += x;
    count += prefixCount[curr - k];
    prefixCount[curr]++;
}
```

#### Longest Subarray with Equal 0s and 1s
```cpp
// Replace 0s with -1, then find longest subarray with sum 0
unordered_map<int,int> firstSeen;
firstSeen[0] = -1;
int sum = 0, maxLen = 0;
for(int i = 0; i < n; i++) {
    sum += (nums[i] == 0 ? -1 : 1);
    if(firstSeen.count(sum)) maxLen = max(maxLen, i - firstSeen[sum]);
    else firstSeen[sum] = i;
}
```

---

## Advanced Algorithms (Quick Reference)

### Sorting Algorithms (know complexity)
| Algorithm | Best | Average | Worst | Space | Stable |
|---|---|---|---|---|---|
| Quick Sort | O(n log n) | O(n log n) | O(n²) | O(log n) | No |
| Merge Sort | O(n log n) | O(n log n) | O(n log n) | O(n) | Yes |
| Heap Sort | O(n log n) | O(n log n) | O(n log n) | O(1) | No |
| Counting Sort | O(n+k) | O(n+k) | O(n+k) | O(k) | Yes |

### Recursion to Iteration
- Any recursive DFS can be converted to iterative using explicit stack
- BFS is naturally iterative (queue-based)

### Segment Tree (when asked)
- Range queries + point updates: O(log n) each
- Build: O(n), Space: O(4n)

```cpp
void build(int node, int l, int r, vector<int>& arr, vector<int>& tree) {
    if(l == r) { tree[node] = arr[l]; return; }
    int mid = (l+r)/2;
    build(2*node, l, mid, arr, tree);
    build(2*node+1, mid+1, r, arr, tree);
    tree[node] = tree[2*node] + tree[2*node+1];
}
int query(int node, int l, int r, int ql, int qr, vector<int>& tree) {
    if(qr < l || r < ql) return 0;
    if(ql <= l && r <= qr) return tree[node];
    int mid = (l+r)/2;
    return query(2*node, l, mid, ql, qr, tree) + query(2*node+1, mid+1, r, ql, qr, tree);
}
```
