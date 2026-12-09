import re
import sys
content = sys.argv[1]

grid = content.splitlines()

# | takes 2 microseconds to print.
# - takes 3 microseconds to print.
# F takes 5 microseconds to print.
# 7 takes 7 microseconds to print.
# L takes 11 microseconds to print.
# J takes 13 microseconds to print.
printConsts = {
  "|": 2,
  "-": 3,
  "F": 5,
  "7": 7,
  "L": 11,
  "J": 13,
  "#": 0,
  ".": 0
}

connectors: dict[frozenset[str], str] = {
  frozenset(("up", "down")): "|",
  frozenset(("left", "right")): "-",
  frozenset(("down", "right")): "F",
  frozenset(("down", "left")): "7",
  frozenset(("up", "right")): "L",
  frozenset(("up", "left")): "J",
  frozenset(): "#"
}

reverseConnectorLookup = {v: k for k, v in connectors.items()}

def invertDirection(direction: str) -> str:
  return {
    "up": "down",
    "down": "up",
    "left": "right",
    "right": "left"
  }[direction]

def getDirection(x, y, nx, ny):
  if nx == x - 1:
    return "left"
  if nx == x + 1:
    return "right"
  if ny == y - 1:
    return "up"
  if ny == y + 1:
    return "down"

def getNeighbours(x, y):
  neighbours = []
  if x > 0:
    neighbours.append((x-1, y))
  if x < len(grid[0]) - 1:
    neighbours.append((x+1, y))
  if y > 0:
    neighbours.append((x, y-1))
  if y < len(grid) - 1:
    neighbours.append((x, y+1))
  return neighbours
changeMade = True
while changeMade:
  changeMade = False
  for y, row in enumerate(grid):
    for x, cell in enumerate(row):
      if cell != ".":
        continue
      neighbours = getNeighbours(x, y)
      connectableNeighbours: list[str] = []
      requiredConnectableNeighbours: list[str] = []
      for neighbour in neighbours:
        nx, ny = neighbour
        direction = getDirection(x, y, nx, ny)
        if grid[ny][nx] == ".":
          connectableNeighbours.append(direction)
        else:
          supportedDirections = reverseConnectorLookup[grid[ny][nx]]
          if supportedDirections and invertDirection(direction) in supportedDirections:
            connectableNeighbours.append(direction)
            requiredConnectableNeighbours.append(direction)
      if (len(connectableNeighbours) == 2):
        grid[y] = grid[y][:x] + connectors[frozenset(connectableNeighbours)] + grid[y][x+1:]
        changeMade = True
      elif (len(requiredConnectableNeighbours) == 2):
        grid[y] = grid[y][:x] + connectors[frozenset(requiredConnectableNeighbours)] + grid[y][x+1:]
        changeMade = True

for row in grid:
  print(row)

def getCellPrintCost(x: int, y: int) -> int:
  baseCost = printConsts[grid[y][x]]
  return baseCost * (1 + x * 1000 + y)

totalCost = 0
for y, row in enumerate(grid):
  for x, cell in enumerate(row):
    totalCost += getCellPrintCost(x, y)
print(totalCost)
