import re
import sys
content = sys.argv[1]

rows = content.splitlines()

allLocationData = dict()

class LocationData:
  def __init__(self, id: str, dependencies: list[str]):
    self.id = id
    self.dependencies = dependencies
    self.coordinates = None
    self.resolved = False

  def resolve(self):
    if self.resolved:
      return True
    for dependencyId in self.dependencies:
      if dependencyId not in allLocationData:
        return False
      dependency = allLocationData[dependencyId]
      if not dependency.resolve():
        return False
    self.calculate()
    self.resolved = True
    return True

  def calculate(self):
    raise NotImplementedError()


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

for row in rows:
  id, instructions = row.split(" is ")

  if instructions.startswith("at "):
    coords = tuple(map(int, instructions[len("at "):].split(",")))
    allLocationData[id] = FixedLocationData(id, coords)
  else:
    relativeMatch = re.fullmatch(r"([+-]\d+),([+-]\d+) from (\w+)", instructions)
    betweenMatch = re.fullmatch(r"between (\w+) and (\w+)", instructions)
    if relativeMatch:
      coords = (int(relativeMatch.group(1)), int(relativeMatch.group(2)))
      dependencyId = relativeMatch.group(3)
      allLocationData[id] = RelativeLocationData(id, dependencyId, coords)
    elif betweenMatch:
      dependencies = (betweenMatch.group(1), betweenMatch.group(2))
      allLocationData[id] = BetweenLocationData(id, dependencies)

allLocationData["SHOVEL"].resolve()
print(allLocationData["SHOVEL"].coordinates)
