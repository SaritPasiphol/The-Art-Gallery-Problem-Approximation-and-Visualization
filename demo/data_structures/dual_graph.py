# src/data_structures/dual_graph.py
import collections

class DualGraph:
    """
    Data structure representing the dual graph of a triangulated polygon.
    Uses an Edge-to-Triangle adjacency list to enable O(n) BFS traversals,
    specifically for 3-coloring the polygon vertices.
    """
    def __init__(self, num_vertices, triangles):
        self.num_vertices = num_vertices
        self.triangles = triangles
        self.edge_to_triangles = collections.defaultdict(list)
        self.colors = [-1] * num_vertices
        
        self._build_adjacency_list()

    def _build_adjacency_list(self):
        """Builds the Edge-to-Triangle mapping in O(n) time."""
        for t_idx, t in enumerate(self.triangles):
            edges = [
                tuple(sorted((t[0], t[1]))),
                tuple(sorted((t[1], t[2]))),
                tuple(sorted((t[2], t[0])))
            ]
            for e in edges:
                self.edge_to_triangles[e].append(t_idx)

    def apply_3_coloring(self):
        """Applies 3-coloring using a BFS Queue traversing the dual graph in O(n) time."""
        if not self.triangles:
            return self.colors

        queue = collections.deque()
        visited_triangles = set()
        
        # Start with the first triangle
        start_t_idx = 0
        t = self.triangles[start_t_idx]
        self.colors[t[0]] = 0
        self.colors[t[1]] = 1
        self.colors[t[2]] = 2
        visited_triangles.add(start_t_idx)
        
        queue.extend([
            tuple(sorted((t[0], t[1]))),
            tuple(sorted((t[1], t[2]))),
            tuple(sorted((t[2], t[0])))
        ])
        
        # Traverse adjacent triangles in O(n)
        while queue:
            edge = queue.popleft()
            for adj_t_idx in self.edge_to_triangles[edge]:
                if adj_t_idx not in visited_triangles:
                    visited_triangles.add(adj_t_idx)
                    u, v = edge
                    
                    # Find the uncolored vertex
                    w = next((vertex for vertex in self.triangles[adj_t_idx] if vertex not in (u, v)), -1)
                    if w != -1:
                        self.colors[w] = 3 - (self.colors[u] + self.colors[v])
                        queue.extend([tuple(sorted((u, w))), tuple(sorted((v, w)))])
        
        return self.colors

    def get_minimum_guards(self):
        """Returns the indices of the vertices assigned the least frequent color."""
        self.apply_3_coloring()
        
        color_counts = {0: 0, 1: 0, 2: 0}
        for c in self.colors:
            if c != -1: 
                color_counts[c] += 1

        if sum(color_counts.values()) == 0: 
            return []
        
        min_color = min(color_counts, key=color_counts.get)
        return [i for i, c in enumerate(self.colors) if c == min_color]