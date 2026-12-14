
# Time and Space Complexity Analysis

This document explains the time and space complexity of the algorithms implemented in the Vaigai Parcel Service project.

## 1. Binary Search

- **Time Complexity:** O(log n)
- **Space Complexity:** O(1)

Binary search repeatedly divides the sorted list into two halves and checks the middle element. Since the search area becomes half after every iteration, the number of comparisons grows logarithmically. It uses only a few variables, so its extra space is constant.

## 2. Merge Sort

- **Time Complexity:** O(n log n)
- **Space Complexity:** O(n)

Merge sort divides the input list into smaller halves until individual elements remain. It then merges these smaller lists in sorted order. There are log n levels of division, and merging takes O(n) time at each level. Additional lists are required during merging, resulting in O(n) space.

## 3. Find Duplicates

- **Time Complexity:** O(n + d log d)
- **Space Complexity:** O(n)

The function uses sets to keep track of previously seen IDs and identify duplicates in a single pass through the input. It then sorts the duplicate IDs using merge sort. Here, n represents the total number of IDs and d represents the number of unique duplicate IDs.

## 4. Top K Heaviest

- **Time Complexity:** O(n log n)
- **Space Complexity:** O(n)

The function sorts all parcels based on their weight in descending order. It uses merge sort to arrange the parcels and then selects the first k parcel IDs. Sorting determines the overall time complexity, while the additional sorted list requires O(n) space.

## 5. Shortest Route

- **Time Complexity:** O((V + E) log V)
- **Space Complexity:** O(V + E)

Dijkstra's algorithm uses a priority queue implemented with a heap to select the town with the smallest known distance. It updates distances to neighbouring towns and continues until the destination is reached. The graph, distance information and priority queue require additional memory.

**Note:** n represents the number of elements, d represents the number of duplicate IDs, V represents the number of vertices (towns), and E represents the number of edges (roads).
