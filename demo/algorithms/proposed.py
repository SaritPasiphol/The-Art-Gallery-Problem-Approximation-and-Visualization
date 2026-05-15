import numpy as np

# ---------------------------------------------------------
# PHASE 2: O(n) Monotone Polygon Triangulation
# ---------------------------------------------------------
def triangulate_monotone_polygon(vertices, indices):
    """
    Triangulates a strictly Y-monotone polygon in O(n) time.
    'indices' is a list of vertex indices representing the monotone polygon in CCW order.
    """
    if len(indices) < 3:
        return []
        
    # 1. Find the top-most and bottom-most vertices to split into left and right chains
    highest_idx = min(range(len(indices)), key=lambda i: vertices[indices[i]][1])
    lowest_idx = max(range(len(indices)), key=lambda i: vertices[indices[i]][1])
    
    # 2. Categorize vertices into left or right chain and sort them top-to-bottom
    # In graphics coordinates (y-axis points down), smaller Y is "higher"
    sorted_nodes = sorted(indices, key=lambda idx: vertices[idx][1])
    
    # Identify which chain each vertex belongs to
    chain = {}
    n = len(indices)
    curr = highest_idx
    while curr != lowest_idx:
        chain[indices[curr]] = 'left'
        curr = (curr + 1) % n
        
    curr = highest_idx
    while curr != lowest_idx:
        if indices[curr] not in chain:
            chain[indices[curr]] = 'right'
        curr = (curr - 1) % n
    chain[indices[lowest_idx]] = 'bottom' # Bottom-most
    chain[indices[highest_idx]] = 'top'   # Top-most

    # 3. Stack-based Greedy Triangulation
    stack = [sorted_nodes[0], sorted_nodes[1]]
    triangles = []
    
    for j in range(2, len(sorted_nodes)):
        v_curr = sorted_nodes[j]
        v_top = stack[-1]
        
        # Case A: Current vertex is on a different chain than the top of the stack
        if chain.get(v_curr, 'unknown') != chain.get(v_top, 'unknown'):
            while len(stack) > 1:
                v_pop = stack.pop()
                # Ensure CCW orientation based on which chain we are crossing
                if chain.get(v_curr) == 'left':
                    triangles.append((v_curr, stack[-1], v_pop))
                else:
                    triangles.append((v_curr, v_pop, stack[-1]))
            stack.pop() # Remove the last element
            stack.append(v_top)
            stack.append(v_curr)
            
        # Case B: Current vertex is on the same chain
        else:
            v_pop = stack.pop()
            while stack:
                # Check if the diagonal is inside the polygon (angle check)
                # This requires a cross-product orientation test similar to your baseline
                v_next = stack[-1]
                p_curr, p_pop, p_next = vertices[v_curr], vertices[v_pop], vertices[v_next]
                
                # Cross product for orientation
                cp = (p_pop[0] - p_curr[0]) * (p_next[1] - p_curr[1]) - (p_pop[1] - p_curr[1]) * (p_next[0] - p_curr[0])
                
                is_valid_diagonal = (chain.get(v_curr) == 'left' and cp > 0) or (chain.get(v_curr) == 'right' and cp < 0)
                
                if is_valid_diagonal:
                    if chain.get(v_curr) == 'left':
                        triangles.append((v_curr, v_next, v_pop))
                    else:
                        triangles.append((v_curr, v_pop, v_next))
                    v_pop = stack.pop()
                else:
                    break
            stack.append(v_pop)
            stack.append(v_curr)
            
    return triangles


# ---------------------------------------------------------
# PHASE 1: O(n log n) Sweep-Line Partitioning Framework
# ---------------------------------------------------------
def categorize_vertex(v_idx, prev_idx, next_idx, vertices):
    """Categorizes a vertex for the sweep-line algorithm."""
    v, v_prev, v_next = vertices[v_idx], vertices[prev_idx], vertices[next_idx]
    
    # Graphics coordinates: smaller Y is higher. 
    # A vertex is above another if its Y is smaller.
    prev_above = v_prev[1] < v[1]
    next_above = v_next[1] < v[1]
    
    # Calculate interior angle orientation
    cp = (v_next[0] - v[0]) * (v_prev[1] - v[1]) - (v_next[1] - v[1]) * (v_prev[0] - v[0])
    is_interior_right = cp > 0
    
    if prev_above and next_above:
        return 'merge' if is_interior_right else 'end'
    elif not prev_above and not next_above:
        return 'split' if is_interior_right else 'start'
    else:
        return 'regular'

def make_monotone(polygon_points):
    """
    Blueprint for Sweep-Line algorithm to partition polygon into monotone pieces.
    Requires a DCEL (Doubly-Connected Edge List) for full implementation.
    """
    vertices = list(polygon_points)
    n = len(vertices)
    
    # 1. Initialize Event Queue (Sort vertices by Y descending, then X ascending)
    # Using indices to keep track of original vertex positions
    event_queue = sorted(range(n), key=lambda i: (vertices[i][1], vertices[i][0]))
    
    # 2. Initialize Sweep-line status (Active edges)
    # To strictly hit O(n log n), this must be a balanced BST (e.g., using `sortedcontainers` or a custom AVL tree).
    # Using a standard list with `bisect` gives O(n^2) worst-case insertion in pure Python.
    active_edges = [] 
    
    # 3. Process Events
    diagonals = []
    helper = {} # Maps edges to their helper vertices
    
    for v_idx in event_queue:
        prev_idx = (v_idx - 1) % n
        next_idx = (v_idx + 1) % n
        v_type = categorize_vertex(v_idx, prev_idx, next_idx, vertices)
        
        # --- SWEEP LINE LOGIC SWITCH ---
        if v_type == 'start':
            # Insert edge into active_edges, set helper to v_idx
            pass 
        elif v_type == 'end':
            # Check helper of previous edge, add diagonal if it's a merge vertex, remove edge
            pass
        elif v_type == 'split':
            # Find edge immediately left of v_idx, add diagonal to its helper, update helper
            pass
        elif v_type == 'merge':
            # Check previous edge helper, add diagonal if merge. Find left edge, check helper, update.
            pass
        elif v_type == 'regular':
            # Depends on whether the interior is to the right or left of the vertex
            pass
            
    # 4. Use the generated diagonals to split the polygon into separate monotone pieces using your DCEL.
    # monotone_polygons = split_polygon_with_diagonals(vertices, diagonals)
    
    # For now, returning a placeholder. You will need to implement the DCEL traversal.
    monotone_polygons = [list(range(n))] # Placeholder: assuming already monotone
    return monotone_polygons

def sweepline_triangulation(polygon_points):
    """
    Main entry point for the Proposed O(n log n) algorithm.
    """
    # Phase 1: Partition into monotone pieces (Sweep-Line)
    monotone_pieces = make_monotone(polygon_points)
    
    # Phase 2: Triangulate each monotone piece (Stack-based)
    all_triangles = []
    for piece_indices in monotone_pieces:
        triangles = triangulate_monotone_polygon(polygon_points, piece_indices)
        all_triangles.extend(triangles)
        
    return all_triangles