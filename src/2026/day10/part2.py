from __future__ import annotations
import sys
import math
import itertools


def nodeDistance(nodeA, nodeB):
  return abs(nodeA[0] - nodeB[0]) + abs(nodeA[1] - nodeB[1])


def getAdjacentCells(point: tuple[int, int], otherUsedPoints: list[tuple[int, int]], grid: list[str]):
  cells: list[tuple[int, int]] = []
  for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
    nx, ny = point[0] + dx, point[1] + dy
    if 0 <= nx < len(grid[ny]) and 0 <= ny < len(grid) and (nx, ny) not in otherUsedPoints and grid[ny][nx] != '#':
      cells.append((nx, ny))
  return cells

smallestH = math.inf

gridHScores: dict[tuple[int,int], int] = None

class Nodes:
  def __init__(self, locations: list[tuple[int,int]], grid: list[str]):
    self.locations = locations
    self.grid = grid
    self.gScore = None
    self.fScore = 0
    self.parent = None

  def heuristic(self, nodeA: tuple[int, int], nodeB: tuple[int, int]):
    if gridHScores is not None:
      return self.presetH(nodeA)
    xDiff = nodeA[0] - nodeB[0]
    yDiff = nodeA[1] - nodeB[1]

    return math.sqrt(xDiff**2 + yDiff**2)

  def presetH(self, nodeA: tuple[int, int]):
    if nodeA not in gridHScores:
      for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
        nx, ny = nodeA[0] + dx, nodeA[1] + dy
        if (nx, ny) in gridHScores:
          gridHScores[nodeA] = gridHScores[(nx, ny)] + 1
          break
    if nodeA not in gridHScores:
      raise ValueError(f"No heuristic found for node {nodeA}")
    return gridHScores.get(nodeA)

  def printGrid(self):
    positions = set(self.locations)
    lines = []
    for y, row in enumerate(self.grid):
      line = []
      for x, cell in enumerate(row):
        if (x, y) in positions:
          line.append('G' if cell == 'S' else '@')
        else:
          line.append('.' if cell == '@' else cell)
      lines.append(''.join(line))
    print('\n'.join(lines), flush=True)

  def setFScore(self, goalNodes: list[tuple[int, int]]):
    h = 0
    for x in range(len(self.locations)):
      h = max(h, self.heuristic(self.locations[x], goalNodes[x]))
    global smallestH
    if h < smallestH:
      smallestH = h
      print(f"New smallestH: {smallestH} (steps: {self.gScore})")
      self.printGrid()
    self.fScore = self.gScore + h
    return self.fScore

  # def setFScore(self, goalNodes: list[tuple[int, int]]):
  #   h = 0
  #   for x in range(len(self.locations)):
  #     h += self.heuristic(self.locations[x], goalNodes[x])
  #   global smallestH
  #   if h < smallestH:
  #     smallestH = h
  #     print(f"New smallestH: {smallestH} (steps: {self.gScore})")
  #     self.printGrid()
  #   self.fScore = self.gScore + (h / len(self.locations))
  #   return self.fScore

  def getNeighbours(self):
    returnList = []
    for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
      nextLocations = []
      moveMade = False
      for point in self.locations:
        nx, ny = point[0] + dx, point[1] + dy
        if 0 <= nx < len(self.grid[ny]) and 0 <= ny < len(self.grid) and self.grid[ny][nx] != '#':
          nextLocations.append((nx, ny))
          moveMade = True
        else:
          nextLocations.append(point)
      if moveMade:
        returnList.append(nextLocations)
    return returnList

    # neighboursPerLocation = []
    # for location in self.locations:
    #   neighboursPerLocation.append(getAdjacentCells(location, self.locations, self.grid))
    # return [
    #   list[tuple[int, int]](combination)
    #   for combination in itertools.product(*neighboursPerLocation)
    #   if len(set(combination)) == len(combination) and self.locations != list(combination)
    # ]

  def getPath(self):
    path: list[list[tuple[int, int]]] = []
    current = self
    while current is not None:
      path.append(current.locations)
      current = current.parent
    return path[::-1]

  def getPathLength(self):
    length = 0
    current = self
    while current.parent is not None:
      length += 1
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
        return (current.getPathLength(), current.getPath())

      # Remove current node from openSet and add it to closedSet
      del self.openSet[str(current)]
      self.closedSet.add(str(current))
      neighbors = current.getNeighbours()
      for neighbor in neighbors:
        neighbourLocationsString = str(neighbor)

        if neighbourLocationsString in self.closedSet:
          continue; # Ignore the neighbor if it's already evaluated

        tentativeGScore = current.gScore + 1

        if not neighbourLocationsString in self.openSet:
          self.openSet[neighbourLocationsString] = Nodes(neighbor, self.grid); # Add neighbor to openSet if not already present

        if self.openSet[neighbourLocationsString].gScore is None or tentativeGScore < self.openSet[neighbourLocationsString].gScore:
          # This path to neighbor is better than any previous one
          self.openSet[neighbourLocationsString].parent = current
          self.openSet[neighbourLocationsString].gScore = tentativeGScore
          self.openSet[neighbourLocationsString].setFScore(self.goalNodes)


    return (None, None); # No path found

content = sys.argv[1]

rows = content.splitlines()
totalOutput = 1

grid = []


def processGrid():
  global totalOutput, smallestH, gridHScores
  smallestH = 0
  targets: list[tuple[int, int]] = []
  starts: list[tuple[int, int]] = []
  for y in range(len(grid)):
    for x in range(len(grid[y])):
      if grid[y][x] == "S":
        targets.append((x, y))
      elif grid[y][x] == "@":
        starts.append((x, y))

  targetGroups: dict[tuple[int, int], set[tuple[int, int]]] = dict()
  outputGridHScores = dict()
  for target in targets:
    startsForTarget = set[tuple[int, int]]()
    for start in starts:
      stepsToReach, steps = MultiAStar(grid, [start], [target]).run()
      if stepsToReach is not None:
        startsForTarget.add(start)
      if steps is not None:
        for i, step in enumerate(steps):
          outputGridHScores[step[0]] = len(steps) - i - 1
    targetGroups[target] = startsForTarget

  startsWithMultipleTargets = []
  output = 0

  targetsInOrder = []

  for start in starts:
    validTargets = [target for target in targets if start in targetGroups.get(target, set())]
    if len(validTargets) == 0:
      print(f"No valid targets for start {start}")
      exit(1)
    elif len(validTargets) > 1:
      print(f"Multiple valid targets for start {start}: {validTargets}")
      startsWithMultipleTargets.append(start)
    else:
      targetsInOrder.append(validTargets[0])

  if len(startsWithMultipleTargets) > 0:
    print(f"Starts with multiple valid targets: {startsWithMultipleTargets}")
    exit(1)

  print(starts, targetsInOrder)
  sys.stdout.flush()
  smallestH = math.inf
  gridHScores = outputGridHScores
  output, _steps = MultiAStar(grid, starts, targetsInOrder).run()
  print(output)
  sys.stdout.flush()
  totalOutput *= output

for y in range(len(rows)):
  if len(rows[y]) == 0 and len(grid) > 0:
    # process this maze
    processGrid()
    grid = []
    gridHScores = None
  else:
    grid.append(rows[y])

if len(grid) > 0:
  processGrid()
  print(totalOutput)
  sys.stdout.flush()

