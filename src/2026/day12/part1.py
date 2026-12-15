from __future__ import annotations
import sys
import math
import re

def nodeDistance(nodeA, nodeB):
  return abs(nodeA[0] - nodeB[0]) + abs(nodeA[1] - nodeB[1])

def getAdjacentCells(point: tuple[int, int], grid: list[str]):
  cells: list[tuple[int, int]] = [(point[0], point[1])]
  for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
    nx, ny = point[0] + dx, point[1] + dy
    if 0 <= ny < len(grid) and 0 <= nx < len(grid[ny]) and grid[ny][nx] != '#':
      cells.append((nx, ny))
  return cells

class MundaneNode:
  def __init__(self, location: tuple[int,int], grid: list[str]):
    self.location = location
    self.grid = grid
    self.gScore = None
    self.fScore = 0
    self.parent = None
    self.assignments = {}

  def setFScore(self, goalNode: tuple[int, int]):
    heuristicScore = nodeDistance(self.location, goalNode)
    self.fScore = self.gScore + heuristicScore
    return self.fScore

  def getNeighbours(self):
    return getAdjacentCells(self.location, self.grid)

  def getPath(self):
    path = []
    current = self
    while current is not None:
      path.append(current.location)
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
    return str(self.location)

class MundaneAStar:
  def __init__(self, grid, startNode: tuple[int, int], goalNode: tuple[int, int]):
    self.startNode = startNode
    self.goalNode = goalNode
    self.grid = grid
    self.openSet: dict[str, MundaneNode] = dict()
    self.openSet[str(startNode)] = MundaneNode(startNode, grid)
    self.openSet[str(startNode)].gScore = 0
    self.openSet[str(startNode)].setFScore(goalNode)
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

      if current.location == self.goalNode:
        return current.getPathLength()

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
          self.openSet[neighbourLocationsString] = MundaneNode(neighbor, self.grid); # Add neighbor to openSet if not already present

        if self.openSet[neighbourLocationsString].gScore is None or tentativeGScore < self.openSet[neighbourLocationsString].gScore:
          # This path to neighbor is better than any previous one
          self.openSet[neighbourLocationsString].parent = current
          self.openSet[neighbourLocationsString].gScore = tentativeGScore
          self.openSet[neighbourLocationsString].setFScore(self.goalNode)

    return None; # No path found


findPointConditions = {
  "UP": lambda col, row, grid: row == 0,
  "DOWN": lambda col, row, grid: row == len(grid) - 1,
  "LEFT": lambda col, row, grid: col == 0,
  "RIGHT": lambda col, row, grid: col == len(grid[0]) - 1
}

nextCells = {
  "UP": lambda location, dirIndex: ((location[0], location[1] - 1), ("DOWN", dirIndex)),
  "DOWN": lambda location, dirIndex: ((location[0], location[1]+ 1), ("UP", dirIndex)),
  "LEFT": lambda location, dirIndex: ((location[0] - 1, location[1]), ("RIGHT", dirIndex)),
  "RIGHT": lambda location, dirIndex: ((location[0] + 1, location[1]), ("LEFT", dirIndex))
}

class Room:
  def __init__(self, id: str):
    self.id = id
    self.mundaneGrid: list[list[str]] = []
    self.recursiveGrid: list[list[str]] = []
    self.distances: dict[tuple[tuple[str, int], tuple[str, int]], int] = dict()

  def getStartingPointForDirection(self, dir: str):
    for y in range(len(self.mundaneGrid)):
      for x in range(len(self.mundaneGrid[0])):
        if findPointConditions[dir](x, y, self.mundaneGrid) and self.mundaneGrid[y][x] == ".":
          return (x, y)
    raise Exception("No starting point found for direction " + dir)

  def __str__(self):
    return f"Room {self.id}, mundaneGrid: {self.mundaneGrid}, recursiveGrid: {self.recursiveGrid}, distances: {self.distances}"

recursionCount = 0

class RecursiveNode:
  def __init__(self, location: tuple[tuple[int, int], tuple[str, int]], grid: list[str], currentRooms: dict[str, Room]):
    self.location = location
    self.grid = grid
    self.rooms = currentRooms
    self.gScore = None
    self.fScore = 0
    self.parent: RecursiveNode = None
    self.assignments = {}

  def setFScore(self, goalNode: None | tuple[tuple[int, int], tuple[str, int]] = None):
    expandedX = self.location[0][0] * (len(self.grid[0]) ** (recursionCount+1))
    expandedY = self.location[0][1] * (len(self.grid[0]) ** (recursionCount+1))

    # h score is simply how far away from the right edge we are if theres no goal
    goalX = expandedX
    goalY = len(self.grid[0]) * (len(self.grid[0]) ** (recursionCount+1))
    if goalNode is not None:
      goalX = goalNode[0][0] * (len(self.grid[0]) ** (recursionCount+1))
      goalY = goalNode[0][1] * (len(self.grid[0]) ** (recursionCount+1))
    heuristicScore = abs(goalX - expandedX) + abs(goalY - expandedY)
    self.fScore = self.gScore + heuristicScore
    return self.fScore

  def getCurrentRoom(self):
    roomId = self.grid[self.location[0][1]][self.location[0][0]]
    return self.rooms[roomId]

  def getDistance(self, otherLocation: tuple[tuple[int, int], tuple[str, int]]):
    if self.location[0] != otherLocation[0]:
      # assume immediate neighbour since thats all we allow the return of in getNeighbours
      return 1
    room = self.getCurrentRoom()
    if room.distances.get((self.location[1], otherLocation[1])) is not None:
      return room.distances[(self.location[1], otherLocation[1])]
    if room.distances.get((otherLocation[1], self.location[1])) is not None:
      return room.distances[(otherLocation[1], self.location[1])]
    raise Exception("Distance not found between locations " + str(self.location) + " and " + str(otherLocation))

  def getNeighbours(self):
    neighbours: list[tuple[tuple[int, int], tuple[str, int]]] = []
    room = self.getCurrentRoom()
    for distance in room.distances:
      if self.location[1] == distance[0]:
        neighbours.append((self.location[0], distance[1]))
      elif self.location[1] == distance[1]:
        neighbours.append((self.location[0], distance[0]))

    if not findPointConditions[self.location[1][0]](self.location[0][0], self.location[0][1], self.grid):
      # if we're at the top/left etc. of our cell, but we're not at the top/left etc. of the grid, we can go one cell up/left still
      neighbours.append(nextCells[self.location[1][0]](self.location[0], self.location[1][1]))

    return neighbours

  def getPath(self):
    path = []
    current = self
    while current is not None:
      path.append({ "location": current.location, "distance": current.getDistance(current.parent.location) if current.parent is not None else 0 })
      current = current.parent
    return path[::-1]

  def getPathLength(self):
    length = 0
    current = self
    while current.parent is not None:
      length += current.getDistance(current.parent.location)
      current = current.parent
    return length

  def __str__(self):
    return str(self.location)

class RecursiveAStar:
  def __init__(self, grid, currentRooms: list[Room], startNode: tuple[tuple[int, int], tuple[str, int]], goalNode: None | tuple[tuple[int, int], tuple[str, int]]):
    self.startNode = startNode
    self.goalNode = goalNode
    self.grid = grid
    self.currentRooms = currentRooms
    self.openSet: dict[str, RecursiveNode] = dict()
    self.openSet[str(startNode)] = RecursiveNode(startNode, grid, currentRooms)
    self.openSet[str(startNode)].gScore = 0
    self.openSet[str(startNode)].setFScore(goalNode)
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

      if current.location == self.goalNode:
        return current.getPathLength()
      elif self.goalNode is None and current.location[1][0] == "RIGHT" and current.location[0][0] == len(self.grid[0]) - 1:
        return current.getPathLength()

      # Remove current node from openSet and add it to closedSet
      del self.openSet[str(current)]
      self.closedSet.add(str(current))
      neighbors = current.getNeighbours()
      for neighbor in neighbors:
        neighbourLocationsString = str(neighbor)

        if neighbourLocationsString in self.closedSet:
          continue; # Ignore the neighbor if it's already evaluated

        tentativeGScore = current.gScore + current.getDistance(neighbor)

        if not neighbourLocationsString in self.openSet:
          self.openSet[neighbourLocationsString] = RecursiveNode(neighbor, self.grid, self.currentRooms); # Add neighbor to openSet if not already present

        if self.openSet[neighbourLocationsString].gScore is None or tentativeGScore < self.openSet[neighbourLocationsString].gScore:
          # This path to neighbor is better than any previous one
          self.openSet[neighbourLocationsString].parent = current
          self.openSet[neighbourLocationsString].gScore = tentativeGScore
          self.openSet[neighbourLocationsString].setFScore(self.goalNode)

    return None; # No path found


content = sys.argv[1]

rows = content.splitlines()

rooms: dict[str, Room] = dict()

currentRoom = None
for row in rows:
  #  Room "T":
  if re.match(r"^Room \".+\":$", row):
    roomId = re.match(r"^Room \"(.+)\":$", row).group(1)
    currentRoom = Room(roomId)
    rooms[roomId] = currentRoom
  elif row.startswith("#") or row.startswith("."):
      currentRoom.mundaneGrid.append(row)
  elif len(row) > 0:
      currentRoom.recursiveGrid.append(row)

for roomId, room in rooms.items():
  points = [[room.getStartingPointForDirection(start), start] for start in ["UP", "DOWN", "LEFT", "RIGHT"]]
  for index, (startLocation, startDir) in enumerate(points):
    for endLocation, endDir in points[index+1::]:
        dist = MundaneAStar(room.mundaneGrid, startLocation, endLocation).run()
        if dist is not None:
          room.distances[((startDir, 0), (endDir, 0))] = dist

requiredRecursions = 9

headRoom = "T"

for i in range(requiredRecursions):
  newRooms: dict[str, Room] = dict()

  for currentRoom in rooms.values():
    possibleStartLocations: list[tuple[tuple[int, int], tuple[str, int]]] = list()

    for direction in ["UP", "DOWN", "LEFT", "RIGHT"]:
      # for dirIndex in range(indexRange):
      for gridIndex in range(len(currentRoom.recursiveGrid)):
        startX = 0
        startY = 0
        if direction == "UP":
          startX = gridIndex
        elif direction == "DOWN":
          startX = gridIndex
          startY = len(currentRoom.recursiveGrid) - 1
        elif direction == "LEFT":
          startY = gridIndex
        elif direction == "RIGHT":
          startY = gridIndex
          startX = len(currentRoom.recursiveGrid[0]) - 1


        roomId = currentRoom.recursiveGrid[startY][startX]
        room = rooms[roomId]
        dirIndexes = set()
        for distance in room.distances:
          if distance[0][0] == direction:
            dirIndexes.add(distance[0][1])
          elif distance[1][0] == direction:
            dirIndexes.add(distance[1][1])

        for dirIndex in dirIndexes:
          possibleStartLocation = ((startX, startY), (direction, dirIndex))
          possibleStartLocations.append(possibleStartLocation)

    newRoom = Room(currentRoom.id)
    newRoom.recursiveGrid = currentRoom.recursiveGrid.copy()
    newRoom.mundaneGrid = currentRoom.mundaneGrid.copy()
    for index, start in enumerate(possibleStartLocations):
      for end in possibleStartLocations[index+1::]:
        result = RecursiveAStar(currentRoom.recursiveGrid, rooms, start, end).run()
        if result is not None:
          newStartPosition = None
          newEndPosition = None
          if start[1][0] == "LEFT" or start[1][0] == "RIGHT":
            newStartPosition = start[0][1] * len(newRoom.recursiveGrid) ** recursionCount + start[1][1]
          else:
            newStartPosition = start[0][0] * len(newRoom.recursiveGrid) ** recursionCount + start[1][1]
          if end[1][0] == "LEFT" or end[1][0] == "RIGHT":
            newEndPosition = end[0][1] * len(newRoom.recursiveGrid) ** recursionCount + end[1][1]
          else:
            newEndPosition = end[0][0] * len(newRoom.recursiveGrid) ** recursionCount + end[1][1]
          newRoom.distances[((start[1][0], newStartPosition), (end[1][0], newEndPosition))] = result
          print(start, end, result)
    # print(newRoom.id, newRoom.distances)
    newRooms[newRoom.id] = newRoom
    # print(newRoom)
    # sys.stdout.flush()

  recursionCount += 1
  rooms = newRooms

  finalRoom = rooms["T"]
  print(finalRoom.id)
  for distance in finalRoom.distances:
    print(distance, finalRoom.distances[distance])
  sys.stdout.flush()
