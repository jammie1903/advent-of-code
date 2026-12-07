import sys
content = sys.argv[1]

rows = content.splitlines()

waypointOrder = ["r", "o", "y", "g", "b", "v"]

for instructions in rows:
  total = 0
  currentWaypoint = "r"
  for next in instructions:
    currentIndex = waypointOrder.index(currentWaypoint)
    nextIndex = waypointOrder.index(next)
    diff = nextIndex - currentIndex
    if (diff <= 0):
      diff += len(waypointOrder)
    currentWaypoint = next
    total += diff

  print("output", total)
  sys.stdout.flush()
