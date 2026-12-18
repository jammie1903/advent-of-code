from __future__ import annotations
from fractions import Fraction

import re
import sys

content = sys.argv[1]

rows = content.splitlines()

class Calculation:
  def __init__(self):
    self.inputs: dict[str, Fraction] = dict()
    self.output = (Fraction(0), Fraction(0))
    self.pivotInput: str | None = None

  def getInput(self, inputId: str) -> Fraction:
    return self.inputs.get(inputId, Fraction(0))

  def hasInput(self, inputId: str) -> bool:
    return inputId in self.inputs

  def setInput(self, inputId: str, value: int):
    self.inputs[inputId] = Fraction(value)

  def setOutput(self, coords: tuple[int, int]):
    self.output = (Fraction(coords[0]), Fraction(coords[1]))

  def getInputIds(self):
    return list(self.inputs.keys())

  def subtract(self, other: Calculation) -> Calculation:
    newCalculation = Calculation()
    newCalculation.pivotInput = self.pivotInput
    newCalculation.inputs = self.inputs.copy()
    for inputId, value in other.inputs.items():
      if inputId not in newCalculation.inputs:
        newCalculation.inputs[inputId] = -value
      else:
        newCalculation.inputs[inputId] -= value
        if newCalculation.inputs[inputId] == 0:
          del newCalculation.inputs[inputId]
    newCalculation.output = (self.output[0] - other.output[0], self.output[1] - other.output[1])
    return newCalculation

  def multiply(self, factor: Fraction) -> Calculation:
    if factor == 0:
      print("Warning: multiplying by zero", self)
    newCalculation = Calculation()
    newCalculation.pivotInput = self.pivotInput
    for inputId, value in self.inputs.items():
      newCalculation.inputs[inputId] = value * factor
    newCalculation.output = (self.output[0] * factor, self.output[1] * factor)
    return newCalculation

  def isPivoted(self):
    return self.pivotInput is not None

  def isValidPivot(self):
    return self.pivotInput is not None \
      and self.pivotInput in self.inputs \
      and len(self.getInputIds()) == 1 \
      and self.inputs[self.pivotInput] == 1

  def setAsPivotForInput(self, inputId: str):
    if self.pivotInput is not None:
      raise ValueError(f"Pivot input already set to {self.pivotInput}")
    self.pivotInput = inputId
    if inputId not in self.inputs:
      raise ValueError(f"Input {inputId} not found in calculation {self.id}")
    divider = self.inputs[inputId]
    for otherInputId in list(self.inputs.keys()):
      self.inputs[otherInputId] /= divider
    self.output = (self.output[0] / divider, self.output[1] / divider)

  def __str__(self):
    inputs = " + ".join(f"{'' if v == 1 else v}{k}" for k, v in self.inputs.items())
    return f"Calculation({inputs}={float(self.output[0])},{float(self.output[1])})"


def getInitialCalculations():
  calculations: list[Calculation] = []
  for row in rows:
    id, instructions = row.split(" is ")

    if instructions.startswith("at "):
      calculation = Calculation()
      coords = tuple(map(int, instructions[len("at "):].split(",")))
      calculation.setInput(id, 1)
      calculation.setOutput(coords)
      calculations.append(calculation)
    else:
      relativeMatch = re.fullmatch(r"([+-]\d+),([+-]\d+) from (\w+)", instructions)
      if relativeMatch:
        coords = (int(relativeMatch.group(1)), int(relativeMatch.group(2)))
        calculation = Calculation()
        calculation.setInput(id, 1)
        calculation.setInput(relativeMatch.group(3), -1)
        calculation.setOutput(coords)
        calculations.append(calculation)
      else:
        betweenMatch = re.fullmatch(r"between (\w+) and (\w+)", instructions)
        if betweenMatch:
          calculation = Calculation()
          calculation.setInput(id, 2)
          calculation.setInput(betweenMatch.group(1), -1)
          calculation.setInput(betweenMatch.group(2), -1)
          calculations.append(calculation)
  return calculations

pivotedIds: list[str] = []

def getNextPivotCalculation(calculations: list[Calculation]):
  for calculation in calculations:
    if not calculation.isPivoted():
      nextPivotId = next((i for i in calculation.getInputIds() if i not in pivotedIds), None)
      if nextPivotId is not None:
        pivotedIds.append(nextPivotId)
        calculation.setAsPivotForInput(nextPivotId)
        return calculation
  return None


def solve():
  calculations = getInitialCalculations()
  pivot = getNextPivotCalculation(calculations)
  while pivot is not None:
    newCalculations: list[Calculation] = []
    for calculation in calculations:
      if calculation == pivot or not calculation.hasInput(pivot.pivotInput):
        newCalculations.append(calculation)
        continue
      factor = calculation.getInput(pivot.pivotInput)
      factoredPivot = pivot.multiply(factor)
      newCalculation = calculation.subtract(factoredPivot)
      newCalculations.append(newCalculation)
    calculations = newCalculations
    pivot = getNextPivotCalculation(calculations)
  output: dict[str, Calculation] = dict()
  for calculation in calculations:
    if calculation.isValidPivot():
      output[calculation.pivotInput] = calculation
  return output

result = solve()

value = result.get("X", result.get("SHOVEL"))
print(value)
