import numpy as np

def cross_product(o, a, b):
    """Returns the 2D cross product of OA and OB vectors."""
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

def is_point_in_triangle(p, a, b, c):
    """Checks if point p is strictly inside triangle abc."""
    cp1 = cross_product(a, b, p)
    cp2 = cross_product(b, c, p)
    cp3 = cross_product(c, a, p)
    
    # If all cross products have the same sign, the point is inside
    has_neg = (cp1 < 0) or (cp2 < 0) or (cp3 < 0)
    has_pos = (cp1 > 0) or (cp2 > 0) or (cp3 > 0)
    return not (has_neg and has_pos)

def is_ear(vertices, i, prev_i, next_i):
    """Checks if the triangle formed by prev_i, i, next_i is an ear."""
    a, b, c = vertices[prev_i], vertices[i], vertices[next_i]
    
    # 1. Check if the interior angle is convex (< 180 degrees)
    if cross_product(a, b, c) <= 0:
        return False
        
    # 2. Check if any other vertex in the polygon is inside this triangle
    for j, p in enumerate(vertices):
        if j in (i, prev_i, next_i):
            continue
        if is_point_in_triangle(p, a, b, c):
            return False
            
    return True

def ear_clipping_triangulation(polygon_points):
    """
    Baseline O(n^2) Ear-Clipping Triangulation.
    Takes a list of [x, y] coordinates. Returns a list of triangles (indices).
    """
    vertices = list(polygon_points)
    indices = list(range(len(vertices)))
    triangles = []
    
    # Ensure polygon is counter-clockwise (you may need a helper function for this)
    # For now, we assume the input generator creates CCW polygons.

    while len(indices) > 3:
        n = len(indices)
        ear_found = False
        
        for i in range(n):
            prev_i = (i - 1) % n
            next_i = (i + 1) % n
            
            if is_ear(vertices, indices[i], indices[prev_i], indices[next_i]):
                # Ear found! Add triangle to results
                triangles.append((indices[prev_i], indices[i], indices[next_i]))
                # Remove the ear tip from the polygon
                indices.pop(i)
                ear_found = True
                break
                
        if not ear_found:
            # Handle edge case: no ear found (usually due to floating point precision or self-intersection)
            print("Warning: No ear found! Check for self-intersections or collinear points.")
            break
            
    # Add the final remaining triangle
    if len(indices) == 3:
        triangles.append((indices[0], indices[1], indices[2]))
        
    return triangles