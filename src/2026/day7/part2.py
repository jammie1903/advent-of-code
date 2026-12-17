from __future__ import annotations
from fractions import Fraction

import re
import sys

content = sys.argv[1]

rows = content.splitlines()

allLocationData: dict[str, LocationData] = dict()
resolutionCount = 0
allIds: list[str] = []

def getIdIndex(id: str):
  if id not in allIds:
    allIds.append(id)
  return allIds.index(id)

class MatrixRow:
  def __init__(self):
    self.value = [Fraction(0) for _ in range(len(allIds) + 1)]

  def setCoefficient(self, name: str, coefficient: int):
    self.value[getIdIndex(name)] = Fraction(coefficient)

  def setConstant(self, value: int):
    self.value[-1] = Fraction(value)

class LocationData:
  def __init__(self, id: str, dependencies: list[str]):
    self.id = id
    self.dependencies = dependencies
    self.coordinates: tuple[int, int] | None = None
    self.resolved = False
    # register the id indexes early
    getIdIndex(id)
    for dep in self.dependencies:
      getIdIndex(dep)

  def resolve(self, callerChain: tuple[str, ...] | None = None):
    if callerChain is None:
      callerChain = ()
    if (self.id in callerChain):
      return False
    if self.resolved:
      return True

    for dependencyId in self.dependencies:
      if dependencyId not in allLocationData:
        return False
      dependency = allLocationData[dependencyId]
      if not dependency.resolved:
        return False
    self.calculate()
    self.resolved = True
    sys.stdout.flush()
    global resolutionCount
    resolutionCount += 1
    return True

  def calculate(self):
    raise NotImplementedError()

  def getDependencyString(self, dependency: str, showResolvedDependencyNames = True):
    dep = allLocationData.get(dependency)
    if dep is not None and dep.coordinates is not None:
      if showResolvedDependencyNames:
        return f"[{dependency}]{dep.coordinates}"
      return f"{dep.coordinates}"
    return "[" + dependency + "]"

  def getFormula(self, showResolvedDependencyNames = True) -> str:
    return f"{self.coordinates}"

  def getFullFormula(self):
    return f"{self.id} = {self.getFormula()}"

  def printFormula(self):
    print(self.getFullFormula())
    return

  def createMatrixRows(self, dimension: int):
    row = MatrixRow()
    if self.resolved:
      row.setCoefficient(self.id, 1)
      row.setConstant(self.coordinates[dimension])
    else:
      self.populateMatrixRow(row, dimension)
    return [row]

  def populateMatrixRow(self, row: MatrixRow, dimension: int):
    raise NotImplementedError()

class FixedLocationData(LocationData):
  def __init__(self, id: str, fixedCoords: tuple[int, int]):
    super().__init__(id, [])
    self.coordinates = fixedCoords
    self.resolved = True

  def calculate(self):
    # no-op
    return

  def getFormula(self, showResolvedDependencyNames = True):
    return str(self.coordinates)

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

  def getFormula(self, showResolvedDependencyNames = True):
    if self.relativeCoords == (0,0):
      if self.id == self.dependencies[0]:
        return "REDUNDANT"
      return f"{self.getDependencyString(self.dependencies[0], showResolvedDependencyNames)}"
    return f"{self.getDependencyString(self.dependencies[0], showResolvedDependencyNames)} + {self.relativeCoords}"

  def populateMatrixRow(self, row: MatrixRow, dimension: int):
    row.setCoefficient(self.id, 1)
    row.setCoefficient(self.dependencies[0], -1)
    row.setConstant(self.relativeCoords[dimension])

class BetweenLocationData(LocationData):
  def __init__(self, id: str, dependencies: tuple[str, str]):
    super().__init__(id, list(dependencies))

  def calculate(self):
    # no-op
    dependency1 = allLocationData[self.dependencies[0]]
    dependency2 = allLocationData[self.dependencies[1]]
    self.coordinates = (
      (dependency1.coordinates[0] + dependency2.coordinates[0]) / 2,
      (dependency1.coordinates[1] + dependency2.coordinates[1]) / 2
    )

  def getFormula(self, showResolvedDependencyNames = True):
    dependency1DisplayValue = self.getDependencyString(self.dependencies[0], showResolvedDependencyNames)
    dependency2DisplayValue = self.getDependencyString(self.dependencies[1], showResolvedDependencyNames)
    alpha = sorted([dependency1DisplayValue, dependency2DisplayValue])
    dependency1DisplayValue, dependency2DisplayValue = alpha[0], alpha[1]
    return f"({dependency1DisplayValue} + {dependency2DisplayValue}) / 2"

  def populateMatrixRow(self, row: MatrixRow, dimension: int):
    row.setCoefficient(self.id, 2)
    row.setCoefficient(self.dependencies[0], -1)
    row.setCoefficient(self.dependencies[1], -1)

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

  def getFormula(self, showResolvedDependencyNames = True):
    return f"2 * {self.getDependencyString(self.dependencies[0], showResolvedDependencyNames)} - {self.getDependencyString(self.dependencies[1], showResolvedDependencyNames)}"

  def populateMatrixRow(self, row: MatrixRow, dimension: int):
    row.setCoefficient(self.id, 1)
    row.setCoefficient(self.dependencies[0], -2)
    row.setCoefficient(self.dependencies[1], 1)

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

  def resolve(self, callerChain: tuple[str, ...] | None = None):
    if callerChain is None:
      callerChain = ()
    if (self.id in callerChain):
      return False

    anyResolved = False
    for child in self.children:
      if child.resolve(callerChain):
        anyResolved = True
        break

    if anyResolved:
      self.calculate()
      self.resolved = True
      return True
    return False

  def calculate(self):
    for child in self.children:
      if child.coordinates is not None:
        self.coordinates = child.coordinates
        break

  def printFormula(self):
    # if self.coordinates is None:
    for child in self.children:
      print(child.getFullFormula())

  def createMatrixRows(self, dimension: int):
    if self.resolved:
      row = MatrixRow()
      row.setCoefficient(self.id, 1)
      row.setConstant(self.coordinates[dimension])
      return [row]
    else:
      return [
        row
        for child in self.children
        for row in child.createMatrixRows(dimension)
      ]

vectorLocationData = []

def formulaExists(newLocation: LocationData):
  if newLocation.id not in allLocationData:
    return False
  existingLocation = allLocationData[newLocation.id]
  if isinstance(existingLocation, CombinedLocationData):
    for child in existingLocation.children:
      if child.getFormula() == newLocation.getFormula():
        return True
    return False
  return existingLocation.getFormula() == newLocation.getFormula()

def storeLocationData(newLocation: LocationData):
  if not isinstance(newLocation, CombinedLocationData) and formulaExists(newLocation):
    return False
  if newLocation.id in allLocationData:
    allLocationData[newLocation.id] = CombinedLocationData(newLocation.id, allLocationData[newLocation.id], newLocation)
  else:
    allLocationData[newLocation.id] = newLocation
  return True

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
      storeLocationData(RelativeLocationData(other.id, values.id, (0, 0)))
    elif other.id == values.id and other.dependencies[0] != values.dependencies[0] and other.dependencies[1] == values.dependencies[1]:
      storeLocationData(RelativeLocationData(other.dependencies[0], values.dependencies[0], (0, 0)))
      storeLocationData(RelativeLocationData(values.dependencies[0], other.dependencies[0], (0, 0)))

def deleteDuplicates():
  deleteCount = 0
  for location in allLocationData.values():
    if isinstance(location, CombinedLocationData):
      newChildren = []
      seen = set(["REDUNDANT"])
      for child in location.children:
        formula = child.getFormula()
        if formula not in seen:
          seen.add(formula)
          newChildren.append(child)
        else:
          deleteCount += 1
      location.children = newChildren
  return deleteCount

deleteDuplicates()
hasAdditions = True
while hasAdditions:
  hasAdditions = False
  for location in allLocationData.values():
    if isinstance(location, CombinedLocationData):
      relativeChildren = [child for child in location.children if isinstance(child, RelativeLocationData)]
      for i, child in enumerate(relativeChildren):
        for nextChild in relativeChildren[i+1:]:
          depA = child.dependencies[0]
          depB = nextChild.dependencies[0]
          if depA == depB:
            continue
          diff = (nextChild.relativeCoords[0] - child.relativeCoords[0], nextChild.relativeCoords[1] - child.relativeCoords[1])
          newA = RelativeLocationData(depA, depB, diff)
          newB = RelativeLocationData(depB, depA, (-diff[0], -diff[1]))
          hasAdditions |= storeLocationData(newA)
          hasAdditions |= storeLocationData(newB)

requiredVariableName = "X"

def replaceReferences(frm: str, to: str):
  for location in allLocationData.values():
    children = [location]
    if isinstance(location, CombinedLocationData):
      children = location.children
    for child in children:
      newDependencies = []
      for dependency in child.dependencies:
        if dependency == frm:
          newDependencies.append(to)
        else:
          newDependencies.append(dependency)
      child.dependencies = newDependencies


def consolidateVariables():
  replaceHappened = True
  while replaceHappened:
    replaceHappened = False
    for location in allLocationData.values():
      if replaceHappened: break
      relativeChildren = []
      if isinstance(location, CombinedLocationData):
        relativeChildren = [child for child in location.children if isinstance(child, RelativeLocationData)]
      elif isinstance(location, RelativeLocationData):
        relativeChildren = [location]
      for relativeChild in relativeChildren:
        if replaceHappened: break
        if relativeChild.relativeCoords == (0, 0) and relativeChild.dependencies[0] != requiredVariableName:
          itemToRemove = allLocationData[relativeChild.dependencies[0]]
          del allLocationData[itemToRemove.id]
          sys.stdout.flush()

          itemToRemove.id = relativeChild.id
          if isinstance(itemToRemove, CombinedLocationData):
            for item in itemToRemove.children:
              item.id = relativeChild.id
          storeLocationData(itemToRemove)
          sys.stdout.flush()
          replaceReferences(relativeChild.dependencies[0], relativeChild.id)
          deleteDuplicates()
          replaceHappened = True
      if replaceHappened: break

consolidateVariables()

def solveCoordinates(dimension: int, traceRows: bool = False):
  matrix = []
  for location in allLocationData.values():
    rows = location.createMatrixRows(dimension)
    matrix.extend([row.value for row in rows])

  matrix.sort(key=lambda x: next((i for i, val in enumerate(x) if val != 0), None))

  nextRow = 0
  for column in range(len(allIds)):
    offset = nextRow
    while offset < len(matrix) and matrix[offset][column] == 0:
      offset += 1
    if offset >= len(matrix):
      continue
    if offset > nextRow:
      matrix[nextRow], matrix[offset] = matrix[offset], matrix[nextRow]

    divider = matrix[nextRow][column]
    for col in range(len(matrix[nextRow])):
      matrix[nextRow][col] /= divider
    index = 0
    while index < len(matrix):
      if index == nextRow or matrix[index][column] == 0:
        index += 1
        continue
      factor = matrix[index][column]
      for col in range(len(matrix[index])):
        matrix[index][col] -= factor * matrix[nextRow][col]
      index += 1
    nextRow += 1

  output = dict()
  for row in matrix:
    coefficientColumns = [i for i, val in enumerate(row[:-1]) if val != 0]
    if len(coefficientColumns) == 1:
      column = coefficientColumns[0]
      output[allIds[column]] = int(row[-1] / row[column])
  return output


xResults = solveCoordinates(0)
yResults = solveCoordinates(1)

print(xResults["X"], yResults["X"])
