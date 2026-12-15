# Algorithm Complexity

| Function | Time complexity | Space complexity | Reason |
|---|---:|---:|---|
| `binary_search` | O(log n) | O(1) | Each comparison halves the remaining search interval and uses a fixed number of variables. |
| `merge_sort` | O(n log n) | O(n) | There are log n split levels and each level merges n items into temporary lists. |
| `find_duplicates` | O(n + d log d) | O(n + d) | Set membership counts IDs in expected O(n); sorting the d distinct repeated IDs costs O(d log d). |
| `top_k_heaviest` | O(n log(min(k, n))) | O(min(k, n)) | `heapq.nsmallest` maintains up to min(k, n) selected parcels and sorts all n when k exceeds n. |
| `shortest_route` | O((V + E) log V) | O(V + E) | Dijkstra's heap processes vertices and edges; lazy queue entries can take O(E) space, alongside O(V) distance and predecessor data. |

Here, n is the input size, d is the number of distinct repeated IDs, V is the number of towns, and E is the number of roads. `find_duplicates` uses expected linear-time hashing to identify repeats; alphabetically ordering arbitrary IDs adds a sorting cost. A strict O(n) total bound and sorted output cannot both be guaranteed for unrestricted IDs in the comparison model.
