from __future__ import annotations
import re
import sys

content = sys.argv[1]

rows = content.splitlines()

allLocationData: dict[str, LocationData] = dict()
resolutionCount = 0

class LocationData:
  def __init__(self, id: str, dependencies: list[str]):
    self.id = id
    self.dependencies = dependencies
    self.coordinates: tuple[int, int] | None = None
    self.resolved = False

  def resolve(self, callerChain: list[str] = [], shouldPrint = True):
    if (self.id in callerChain):
      return False
    # if shouldPrint:
      # print(f"Resolving {self.id}, callerChain={callerChain}")
    if self.resolved:
      # if shouldPrint:
        # print(f"Previously resolved {self.id} with coordinates {self.coordinates}")
      return True
    for dependencyId in self.dependencies:
      if dependencyId not in allLocationData:
        # Print this one anyway
        print(f"Dependency {dependencyId} not found for {self.id}")
        return False
      dependency = allLocationData[dependencyId]
      if not dependency.resolve(callerChain + [self.id]):
        # if shouldPrint:
          # print(f"Failed to resolve dependency {dependencyId} for {self.id}")
        return False
    self.calculate()
    self.resolved = True
    global resolutionCount
    resolutionCount += 1
    # if shouldPrint:
      # print(f"Resolved {self.id} with coordinates {self.coordinates}")
    return True

  def calculate(self):
    raise NotImplementedError()

  def _format(self, indent: int = 0) -> str:
    dependencyIds = [
      dependency.id if isinstance(dependency, LocationData) else dependency
      for dependency in self.dependencies
    ]
    return (
      f"{' ' * indent}{type(self).__name__}(id={self.id}, dependencies={dependencyIds}, "
      f"coordinates={self.coordinates}, resolved={self.resolved})"
    )

  def _tree_children(self) -> list[tuple[str, LocationData]]:
    return [
      (f"dependency {dependencyId}", allLocationData[dependencyId])
      for dependencyId in self.dependencies
      if dependencyId in allLocationData
    ]

  def _format_tree(self, indent: int = 0, visited: set[int] | None = None) -> str:
    if visited is None:
      visited = set()
    objectId = id(self)
    if objectId in visited:
      return ""

    visited.add(objectId)
    unvisitedChildren = [
      (label, child)
      for label, child in self._tree_children()
      if id(child) not in visited
    ]
    formatted = self._format(indent)
    if not self.resolved and not unvisitedChildren:
      formatted = f"\033[31m{formatted}\033[0m"

    lines = [formatted]
    for label, child in unvisitedChildren:
      childText = child._format_tree(indent + 2, visited)
      if childText:
        lines.append(f"{' ' * (indent + 1)}{label}:")
        lines.append(childText)
    return "\n".join(lines)

  def __str__(self) -> str:
    return self._format_tree()


class FixedLocationData(LocationData):
  def __init__(self, id: str, fixedCoords: tuple[int, int]):
    super().__init__(id, [])
    self.coordinates = fixedCoords
    self.resolved = True

  def calculate(self):
    # no-op
    return

class RelativeLocationData(LocationData):
  def __init__(self, id: str, dependencyId: str, relativeCoords: tuple[int, int]):
    super().__init__(id, [dependencyId])
    self.relativeCoords = relativeCoords

  def calculate(self):
    # no-op
    dependency = allLocationData[self.dependencies[0]]
    self.coordinates = (
      dependency.coordinates[0] + self.relativeCoords[0],
      dependency.coordinates[1] + self.relativeCoords[1]
    )

  def _format(self, indent: int = 0) -> str:
    return (
      f"{super()._format(indent)}\n"
      f"{' ' * (indent + 1)}relativeCoords={self.relativeCoords}"
    )

class BetweenLocationData(LocationData):
  def __init__(self, id: str, dependencies: tuple[str, str]):
    super().__init__(id, list(dependencies))

  def calculate(self):
    # no-op
    dependency1 = allLocationData[self.dependencies[0]]
    dependency2 = allLocationData[self.dependencies[1]]
    self.coordinates = (
      (dependency1.coordinates[0] + dependency2.coordinates[0]) // 2,
      (dependency1.coordinates[1] + dependency2.coordinates[1]) // 2
    )

class VectorLocationData(LocationData):
  def __init__(self, id: str, dependencies: tuple[str, str]):
    super().__init__(id, list(dependencies))

  def calculate(self):
    # This location is the reflection of dependency2 across dependency1,
    # where dependency1 is the midpoint: target = 2 * midpoint - endpoint.
    dependency1 = allLocationData[self.dependencies[0]]
    dependency2 = allLocationData[self.dependencies[1]]
    if dependency1.coordinates is None or dependency2.coordinates is None:
      raise ValueError(f"Cannot calculate {self.id}: dependency coordinates are unresolved")
    self.coordinates = (
      2 * dependency1.coordinates[0] - dependency2.coordinates[0],
      2 * dependency1.coordinates[1] - dependency2.coordinates[1]
    )

class CombinedLocationData(LocationData):
  def __init__(self, id: str, locationDataA: LocationData, locationDataB: LocationData):
    children = []
    if isinstance(locationDataA, CombinedLocationData):
      children.extend(locationDataA.children)
    else:
      children.append(locationDataA)
    if isinstance(locationDataB, CombinedLocationData):
      children.extend(locationDataB.children)
    else:
      children.append(locationDataB)
    self.children = children
    super().__init__(id, [])

  def resolve(self, callerChain: list[str] = [], shouldPrint = True):
    if (self.id in callerChain):
      return False
    # if shouldPrint:
      # print(f"Resolving {self.id}, callerChain={callerChain}")

    anyResolved = False
    for child in self.children:
      if child.resolve(callerChain, False):
        anyResolved = True

    if anyResolved:
      self.calculate()
      self.resolved = True
      # if shouldPrint:
        # print(f"Resolved {self.id} with coordinates {self.coordinates}")
      return True
    # if shouldPrint:
      # print(f"Failed to resolve any child dependency for {self.id}")
      # print(self)
    return False

  def calculate(self):
    for child in self.children:
      if child.coordinates is not None:
        self.coordinates = child.coordinates
        break

  def _format(self, indent: int = 0) -> str:
    return super()._format(indent)

  def _tree_children(self) -> list[tuple[str, LocationData]]:
    children = super()._tree_children()
    children.extend(("constraint", child) for child in self.children)
    return children

vectorLocationData = []

def storeLocationData(newLocation: LocationData):
  if newLocation.id in allLocationData:
    allLocationData[newLocation.id] = CombinedLocationData(newLocation.id, allLocationData[newLocation.id], newLocation)
  else:
    allLocationData[newLocation.id] = newLocation

def processRow(row: str):
  id, instructions = row.split(" is ")

  newLocationData: list[LocationData] = []

  if instructions.startswith("at "):
    coords = tuple(map(int, instructions[len("at "):].split(",")))
    newLocationData.append(FixedLocationData(id, coords))
  else:
    relativeMatch = re.fullmatch(r"([+-]\d+),([+-]\d+) from (\w+)", instructions)
    betweenMatch = re.fullmatch(r"between (\w+) and (\w+)", instructions)
    if relativeMatch:
      coords = (int(relativeMatch.group(1)), int(relativeMatch.group(2)))
      dependencyId = relativeMatch.group(3)
      newLocationData.append(RelativeLocationData(id, dependencyId, coords))
      newLocationData.append(RelativeLocationData(dependencyId, id, (coords[0] * -1, coords[1] * -1)))

    elif betweenMatch:
      dependencies = (betweenMatch.group(1), betweenMatch.group(2))
      newLocationData.append(BetweenLocationData(id, dependencies))
      newVectorData1 = VectorLocationData(betweenMatch.group(1), (id, betweenMatch.group(2)))
      newVectorData2 = VectorLocationData(betweenMatch.group(2), (id, betweenMatch.group(1)))
      newLocationData.append(newVectorData1)
      newLocationData.append(newVectorData2)
      vectorLocationData.append(newVectorData1)
      vectorLocationData.append(newVectorData2)

  for newLocation in newLocationData:
    storeLocationData(newLocation)


for row in rows:
  processRow(row)


for values in vectorLocationData:
  # find any other entries in the vectorLocationData that share the same dependencies
  for other in vectorLocationData:
    if other.id != values.id and set(other.dependencies) == set(values.dependencies):
      storeLocationData(RelativeLocationData(values.id, other.id, (0, 0)))



# print(allLocationData["NSDJHS"])
# print(allLocationData["TMJ"])

# anyResolved = True
# while any(not locationData.resolved for locationData in allLocationData.values()):
#   anyResolved = False
#   for locationData in allLocationData.values():
#     if not locationData.resolved and locationData.resolve():
#       anyResolved = True
#   if not anyResolved:
#     print("No progress can be made, stopping resolution.")
#     # print out the first one that is still not resolved
#     for locationData in allLocationData.values():
#       if not locationData.resolved:
#         print(locationData.id)
#         break
#     break
# for locationData in allLocationData.values():
#   print(locationData)

allLocationData["X"].resolve()
print(resolutionCount)
resolutionCount = 0
allLocationData["X"].resolve()
print(resolutionCount)
resolutionCount = 0
allLocationData["X"].resolve()
print(resolutionCount)
# print(allLocationData["X"])



# JH is between DTCGGQ and X
