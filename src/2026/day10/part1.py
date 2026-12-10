from __future__ import annotations
import sys
import math
import itertools


def nodeDistance(nodeA, nodeB):
  return abs(nodeA[0] - nodeB[0]) + abs(nodeA[1] - nodeB[1])

def distance(nodesA: list[tuple[int, int]], nodesB: list[tuple[int, int]]):
  if len(nodesA) != len(nodesB):
      raise ValueError("Node lists must have the same length")

  return sum(
      nodeDistance(nodeA, nodeB)
      for nodeA, nodeB in zip(nodesA, nodesB)
  )


def minimumLocationAssignment(locations, targets):
  if len(locations) > len(targets):
    raise ValueError("There must be at least as many targets as locations")

  n = len(locations)
  m = len(targets)
  costs = [
    [nodeDistance(location, target) for target in targets]
    for location in locations
  ]

  # Hungarian (minimum-cost) algorithm for a rectangular n x m cost matrix.
  u = [0] * (n + 1)
  v = [0] * (m + 1)
  targetForLocation = [0] * (m + 1)
  previousTarget = [0] * (m + 1)

  for locationIndex in range(1, n + 1):
    targetForLocation[0] = locationIndex
    column = 0
    minimums = [math.inf] * (m + 1)
    visited = [False] * (m + 1)

    while True:
      visited[column] = True
      location = targetForLocation[column]
      delta = math.inf
      nextColumn = 0

      for targetIndex in range(1, m + 1):
        if visited[targetIndex]:
          continue
        current = costs[location - 1][targetIndex - 1] - u[location] - v[targetIndex]
        if current < minimums[targetIndex]:
          minimums[targetIndex] = current
          previousTarget[targetIndex] = column
        if minimums[targetIndex] < delta:
          delta = minimums[targetIndex]
          nextColumn = targetIndex

      for targetIndex in range(m + 1):
        if visited[targetIndex]:
          u[targetForLocation[targetIndex]] += delta
          v[targetIndex] -= delta
        else:
          minimums[targetIndex] -= delta

      column = nextColumn
      if targetForLocation[column] == 0:
        break

    while True:
      previousColumn = previousTarget[column]
      targetForLocation[column] = targetForLocation[previousColumn]
      column = previousColumn
      if column == 0:
        break

  assignments = []
  total = 0
  for targetIndex in range(1, m + 1):
    locationIndex = targetForLocation[targetIndex]
    if locationIndex != 0:
      location = locations[locationIndex - 1]
      target = targets[targetIndex - 1]
      cost = costs[locationIndex - 1][targetIndex - 1]
      assignments.append((location, target))
      total += cost

  return total, assignments


def getAdjacentCells(point: tuple[int, int], otherUsedPoints: list[tuple[int, int]], grid: list[str]):
  cells: list[tuple[int, int]] = [(point[0], point[1])]
  for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
    nx, ny = point[0] + dx, point[1] + dy
    if 0 <= nx < len(grid[ny]) and 0 <= ny < len(grid) and (nx, ny) not in otherUsedPoints and grid[ny][nx] != '#':
      cells.append((nx, ny))
  return cells

class Nodes:
  def __init__(self, locations: list[tuple[int,int]], grid: list[str]):
    self.locations = locations
    self.grid = grid
    self.gScore = None
    self.fScore = 0
    self.parent = None
    self.assignments = {}

  def setFScore(self, goalNodes: list[tuple[int, int]]):
    heuristicScore, self.assignments = minimumLocationAssignment(
      self.locations,
      goalNodes
    )
    self.fScore = self.gScore + heuristicScore
    return self.fScore

  def getNeighbours(self):
    neighboursPerLocation = []
    for location in self.locations:
      neighboursPerLocation.append(getAdjacentCells(location, self.locations, self.grid))
    return [
      list[tuple[int, int]](combination)
      for combination in itertools.product(*neighboursPerLocation)
      if len(set(combination)) == len(combination) and self.locations != list(combination)
    ]

  def getPath(self):
    path = []
    current = self
    while current is not None:
      path.append(current.locations)
      current = current.parent
    return path[::-1]

  def getPathLength(self):
    length = 0
    current = self
    while current.parent is not None:
      length += distance(current.locations, current.parent.locations)
      current = current.parent
    return length

  def __str__(self):
    return str(self.locations)

class MultiAStar:
  def __init__(self, grid, startNodes: list[tuple[int, int]], goalNodes: list[tuple[int, int]]):
    self.startNodes = startNodes
    self.goalNodes = goalNodes
    self.grid = grid
    self.openSet: dict[str, Nodes] = dict()
    self.openSet[str(startNodes)] = Nodes(startNodes, grid)
    self.openSet[str(startNodes)].gScore = 0
    self.openSet[str(startNodes)].setFScore(goalNodes)
    self.closedSet: set[str] = set()
    self.cameFrom = dict()

  def getLowestFScoreNode(self):
    lowestNode = None
    lowestFScore = math.inf

    for node in self.openSet.values():
      if node.fScore < lowestFScore:
        lowestFScore = node.fScore
        lowestNode = node

    return lowestNode

  def run(self):
    while len(self.openSet) > 0:
      current = self.getLowestFScoreNode()

      if current.locations == self.goalNodes:
        return current.getPathLength()

      # Remove current node from openSet and add it to closedSet
      del self.openSet[str(current)]
      self.closedSet.add(str(current))
      neighbors = current.getNeighbours()
      for neighbor in neighbors:
        neighbourLocationsString = str(neighbor)

        if neighbourLocationsString in self.closedSet:
          continue; # Ignore the neighbor if it's already evaluated

        tentativeGScore = current.gScore + distance(current.locations, neighbor)

        if not neighbourLocationsString in self.openSet:
          self.openSet[neighbourLocationsString] = Nodes(neighbor, self.grid); # Add neighbor to openSet if not already present

        if self.openSet[neighbourLocationsString].gScore is None or tentativeGScore < self.openSet[neighbourLocationsString].gScore:
          # This path to neighbor is better than any previous one
          self.openSet[neighbourLocationsString].parent = current
          self.openSet[neighbourLocationsString].gScore = tentativeGScore
          self.openSet[neighbourLocationsString].setFScore(self.goalNodes)


    return None; # No path found

content = sys.argv[1]

rows = content.splitlines()
totalOutput = 1

grid = []

def processGrid():
  global totalOutput
  targets: list[tuple[int, int]] = []
  starts: list[tuple[int, int]] = []
  for y in range(len(grid)):
    for x in range(len(grid[y])):
      if grid[y][x] == "S":
        targets.append((x, y))
      elif grid[y][x] == "@":
        starts.append((x, y))

  targetGroups: dict[tuple[int, int], set[tuple[int, int]]] = dict()
  distances: dict[tuple[tuple[int, int], tuple[int, int]], int] = dict()

  for target in targets:
    startsForTarget = set[tuple[int, int]]()
    for start in starts:
      stepsToReach = MultiAStar(grid, [start], [target]).run()
      if stepsToReach is not None:
        startsForTarget.add(start)
        distances[(start, target)] = stepsToReach
    targetGroups[target] = startsForTarget
  # aStar = MultiAStar(grid, starts, targets)

  startsWithMultipleTargets = []
  output = 0

  for start in starts:
    validTargets = [target for target in targets if start in targetGroups.get(target, set())]
    if len(validTargets) == 0:
      print(f"No valid targets for start {start}")
      exit(1)
    elif len(validTargets) > 1:
      print(f"Multiple valid targets for start {start}: {validTargets}")
      startsWithMultipleTargets.append(start)
    else:
      output += distances[(start, validTargets[0])]

  if len(startsWithMultipleTargets) > 0:
    print(f"Starts with multiple valid targets: {startsWithMultipleTargets}")
    # TODO handle these
  print(output)
  totalOutput *= output

for y in range(len(rows)):
  if len(rows[y]) == 0 and len(grid) > 0:
    # process this maze
    processGrid()
    grid = []
  else:
    grid.append(rows[y])

if len(grid) > 0:
  processGrid()
  print(totalOutput)
  sys.stdout.flush()

