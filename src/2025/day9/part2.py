import sys

content = sys.argv[1]
lines = content.split("\n")

# Parse polygon vertices
polygon = []
for line in lines:
    if not line.strip():
        continue
    x, y = line.split(",")
    polygon.append((int(x), int(y)))

def getArea(pointA, pointB):
  return (1 + abs(pointA[0] - pointB[0])) * (1 + abs(pointA[1] - pointB[1]))

def orientation(p, q, r):
    val = (q[1] - p[1]) * (r[0] - q[0]) - (q[0] - p[0]) * (r[1] - q[1])
    if val == 0:
        return 0  # collinear
    return 1 if val > 0 else -1  # clockwise or counterclockwise

def do_segments_cross(a1, a2, b1, b2):
    """Check if line segment a1-a2 crosses segment b1-b2"""

    # If segments share an endpoint, they don't "cross" in the problematic way
    if a1 == b1 or a1 == b2 or a2 == b1 or a2 == b2:
        return False

    # Special case: Check if endpoint of one segment lies on the other segment
    # If so, it's a touch/overlap, not a crossing
    def point_on_segment(p, seg_start, seg_end):
        """Check if point p lies on segment from seg_start to seg_end"""
        if orientation(seg_start, seg_end, p) != 0:
            return False  # Not collinear
        # Check if p is within the bounding box
        return (min(seg_start[0], seg_end[0]) <= p[0] <= max(seg_start[0], seg_end[0]) and
                min(seg_start[1], seg_end[1]) <= p[1] <= max(seg_start[1], seg_end[1]))

    # If any endpoint lies on the other segment, it's not a crossing
    if (point_on_segment(a1, b1, b2) or point_on_segment(a2, b1, b2) or
        point_on_segment(b1, a1, a2) or point_on_segment(b2, a1, a2)):
        return False

    # Calculate cross products to determine orientation
    o1 = orientation(a1, a2, b1)
    o2 = orientation(a1, a2, b2)
    o3 = orientation(b1, b2, a1)
    o4 = orientation(b1, b2, a2)

    # General case: segments cross if orientations differ
    if o1 != o2 and o3 != o4:
        return True

    return False

def is_point_inside_or_on_boundary(pt, poly, debug=False):
    """Ray casting: count crossings, treating boundary as inside"""
    px, py = pt

    # Check if point is exactly on a polygon vertex
    if pt in poly:
        return True

    # Check if point is on a polygon edge
    n = len(poly)
    for i in range(n):
        v1 = poly[i]
        v2 = poly[(i + 1) % n]

        # Check if point is on this edge (between v1 and v2)
        min_x, max_x = min(v1[0], v2[0]), max(v1[0], v2[0])
        min_y, max_y = min(v1[1], v2[1]), max(v1[1], v2[1])

        if min_x <= px <= max_x and min_y <= py <= max_y:
            # Check collinearity using cross product
            cross = (py - v1[1]) * (v2[0] - v1[0]) - (px - v1[0]) * (v2[1] - v1[1])
            if abs(cross) < 1e-9:  # Use small epsilon for floating point comparison
                if debug:
                    print(f"    Point is ON edge {v1}-{v2}")
                return True

    # Standard ray casting for interior points
    crossings = 0
    for i in range(n):
        v1 = poly[i]
        v2 = poly[(i + 1) % n]

        if ((v1[1] > py) != (v2[1] > py)):
            x_intersect = v1[0] + (py - v1[1]) * (v2[0] - v1[0]) / (v2[1] - v1[1])
            if px < x_intersect:
                crossings += 1
                if debug:
                    print(f"    Ray crosses edge {v1}-{v2} at x={x_intersect}")

    if debug:
        print(f"    Total crossings: {crossings}, inside: {crossings % 2 == 1}")

    return crossings % 2 == 1

def rectangle_contained_in_polygon(min_x, min_y, max_x, max_y, poly):
    """Returns True if rectangle is fully inside polygon"""
    # Four corners of rectangle
    corners = [
        (min_x, min_y),
        (max_x, min_y),
        (max_x, max_y),
        (min_x, max_y)
    ]

    # Check if ALL corners are inside or on boundary
    if not all(is_point_inside_or_on_boundary(corner, poly) for corner in corners):
        return False

    # Four edges of rectangle
    rect_edges = [
        (corners[0], corners[1]),
        (corners[1], corners[2]),
        (corners[2], corners[3]),
        (corners[3], corners[0])
    ]

    # Check if any rectangle edge properly crosses any polygon edge
    # (sharing endpoints is OK, but crossing through is not)
    n = len(poly)
    for rect_edge in rect_edges:
        for i in range(n):
            poly_edge = (poly[i], poly[(i + 1) % n])
            if do_segments_cross(rect_edge[0], rect_edge[1], poly_edge[0], poly_edge[1]):
                return False

    # Check the CENTER of the rectangle - if corners are in but center is out,
    # the rectangle wraps around outside the polygon
    center_x = (min_x + max_x) / 2.0
    center_y = (min_y + max_y) / 2.0
    if not is_point_inside_or_on_boundary((center_x, center_y), poly):
        return False

    return True
# area = 0

# indexA = 0
# for point in polygon:
#   for otherPoint in polygon[indexA + 1:]:
#     r = [min(point[0], otherPoint[0]), min(point[1], otherPoint[1]), max(point[0], otherPoint[0]), max(point[1], otherPoint[1])]
#     if rectangle_contained_in_polygon(r[0], r[1], r[2], r[3], polygon):
#       area = max(area, getArea(point, otherPoint))
#   indexA += 1

# print("result", area)

# sys.stdout.flush()



area = 0

print(f"Polygon: {polygon}")
print()

indexA = 0
test_count = 0
for point in polygon:
  for otherPoint in polygon[indexA + 1:]:
    r = [min(point[0], otherPoint[0]), min(point[1], otherPoint[1]), max(point[0], otherPoint[0]), max(point[1], otherPoint[1])]

    # Test the specific rectangle you mentioned
    if (r[0] == 7 and r[1] == 1 and r[2] == 11 and r[3] == 3) or test_count < 3:
        print(f"\n=== Testing rectangle from {point} to {otherPoint} ===")
        print(f"Rectangle bounds: ({r[0]},{r[1]}) to ({r[2]},{r[3]})")

        corners = [
            (r[0], r[1]),
            (r[2], r[1]),
            (r[2], r[3]),
            (r[0], r[3])
        ]

        print("Corner checks:")
        for corner in corners:
            inside = is_point_inside_or_on_boundary(corner, polygon)
            print(f"  {corner}: {inside}")

        # Check for edge crossings
        rect_edges = [
            (corners[0], corners[1]),
            (corners[1], corners[2]),
            (corners[2], corners[3]),
            (corners[3], corners[0])
        ]

        print("Edge crossing checks:")
        n = len(polygon)
        found_crossing = False
        for rect_edge in rect_edges:
            for i in range(n):
                poly_edge = (polygon[i], polygon[(i + 1) % n])
                if do_segments_cross(rect_edge[0], rect_edge[1], poly_edge[0], poly_edge[1]):
                    print(f"  CROSSING: Rect edge {rect_edge[0]}-{rect_edge[1]} crosses poly edge {poly_edge[0]}-{poly_edge[1]}")
                    found_crossing = True

        if not found_crossing:
            print("  No edge crossings found")

        test_count += 1

    if rectangle_contained_in_polygon(r[0], r[1], r[2], r[3], polygon):
      current_area = getArea(point, otherPoint)

      # Debug specific problematic rectangle
      if r[0] == 2 and r[1] == 3 and r[2] == 9 and r[3] == 5:
          print(f"\n!!! Checking problematic rectangle (2,3) to (9,5) !!!")
          print(f"Corners: (2,3), (9,3), (9,5), (2,5)")
          print(f"Corner (9,3) inside?")
          result = is_point_inside_or_on_boundary((9, 3), polygon, debug=True)
          print(f"  Result: {result}")
          print(f"Center (5.5, 4) inside?")
          result = is_point_inside_or_on_boundary((5.5, 4), polygon, debug=True)
          print(f"  Result: {result}")

      print(f"\n✓✓✓ VALID RECTANGLE FOUND: ({r[0]},{r[1]}) to ({r[2]},{r[3]}), area={current_area}")
      area = max(area, current_area)
  indexA += 1

print(f"\nFinal result: {area}")

sys.stdout.flush()
