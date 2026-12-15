"""Core searching, sorting, duplicate, parcel ranking, and route algorithms."""

import heapq


# AI-assisted (Copilot); review and test against the assignment examples.
def binary_search(sorted_items, target):
    """Return the index of target in a sorted list, or -1 when it is absent."""
    low = 0
    high = len(sorted_items) - 1

    while low <= high:
        middle = (low + high) // 2
        if sorted_items[middle] == target:
            return middle
        if sorted_items[middle] < target:
            low = middle + 1
        else:
            high = middle - 1

    return -1


# AI-assisted (Copilot); review and test against the assignment examples.
def merge_sort(items, key=None):
    """Return a stable, sorted copy of items without changing the input."""
    key_function = key if key is not None else lambda item: item

    def sort_range(values):
        if len(values) <= 1:
            return values

        middle = len(values) // 2
        left = sort_range(values[:middle])
        right = sort_range(values[middle:])
        merged = []
        left_index = 0
        right_index = 0

        while left_index < len(left) and right_index < len(right):
            if key_function(left[left_index]) <= key_function(right[right_index]):
                merged.append(left[left_index])
                left_index += 1
            else:
                merged.append(right[right_index])
                right_index += 1

        merged.extend(left[left_index:])
        merged.extend(right[right_index:])
        return merged

    return sort_range(list(items))


# AI-assisted (Copilot); review and test against the assignment examples.
def find_duplicates(ids):
    """Return each repeated ID once, in alphabetical order."""
    seen = set()
    duplicates = set()

    for parcel_id in ids:
        if parcel_id in seen:
            duplicates.add(parcel_id)
        else:
            seen.add(parcel_id)

    return merge_sort(duplicates)


# AI-assisted (Copilot); review and test against the assignment examples.
def top_k_heaviest(parcels, k):
    """Return up to k parcel IDs by descending weight, then ascending ID."""
    if k <= 0:
        return []

    heaviest = heapq.nsmallest(
        k,
        parcels,
        key=lambda parcel: (-parcel[1], parcel[0]),
    )
    return [parcel_id for parcel_id, _ in heaviest]


# AI-assisted (Copilot); review and test against the assignment examples.
def build_graph(rows):
    """Build an undirected weighted graph from road rows."""
    graph = {}
    for town_a, town_b, km in rows:
        graph.setdefault(town_a, {})[town_b] = km
        graph.setdefault(town_b, {})[town_a] = km
    return graph


# AI-assisted (Copilot); review and test against the assignment examples.
def shortest_route(graph, start, end):
    """Return the shortest route distance and towns using Dijkstra's algorithm."""
    if start not in graph:
        raise ValueError("Unknown town: {}".format(start))
    if end not in graph:
        raise ValueError("Unknown town: {}".format(end))
    if start == end:
        return 0, [start]

    distances = {start: 0}
    previous_town = {}
    pending = [(0, start)]

    while pending:
        distance, town = heapq.heappop(pending)
        if distance != distances.get(town):
            continue
        if town == end:
            break

        for neighbour, road_km in graph[town].items():
            new_distance = distance + road_km
            if new_distance < distances.get(neighbour, float("inf")):
                distances[neighbour] = new_distance
                previous_town[neighbour] = town
                heapq.heappush(pending, (new_distance, neighbour))

    if end not in distances:
        return None, []

    route = [end]
    while route[-1] != start:
        route.append(previous_town[route[-1]])
    route.reverse()
    return distances[end], route
