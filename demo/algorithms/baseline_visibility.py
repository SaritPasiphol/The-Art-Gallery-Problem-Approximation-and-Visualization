# algorithms/baseline_visibility.py

def get_baseline_visibility(triangles, guards):
    """
    Baseline Visibility (MVP): Returns all triangles that have at least one guard vertex.
    This is extremely fast but ignores true line-of-sight occlusion within the triangle itself
    or across adjacent regions.
    
    Args:
        triangles (list of tuples): List of vertex indices forming triangles.
        guards (list of ints): Indices of vertices where guards are placed.
        
    Returns:
        list: A subset of triangles considered "visible" to the guards.
    """
    vis = {g: [] for g in guards}
    guard_set = set(guards)
    
    for t in triangles:
        for v in t:
            if v in guard_set:
                vis[v].append(t)
                
    return vis
