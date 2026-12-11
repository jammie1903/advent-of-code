from __future__ import annotations
import sys

content = sys.argv[1]

rows = content.splitlines()

def asNumber(val: str, acc: int):
  if (val == "acc"):
    return acc
  return int(val)

mathematicalOperators = {
  "+": lambda a, b: a + b,
  "-": lambda a, b: a - b,
}

logicalOperators = {
  "<": lambda a, b: a < b,
  ">": lambda a, b: a > b,
}

def checkCondition(condition: list[str] | None, currentAcc: int):
  if condition is None:
    return True
  left = asNumber(condition[0], currentAcc)
  operator = condition[1]
  right = asNumber(condition[2], currentAcc)
  return logicalOperators[operator](left, right)

def calculateValue(calculation: list[str], currentAcc: int):
  operator = calculation[1]

  if calculation[0] == "acc":
    left = asNumber(calculation[0], currentAcc)
    right = -asNumber(calculation[2], currentAcc)
    return mathematicalOperators[operator](left, right)
  if operator == "-":
    left = asNumber(calculation[0], currentAcc)
    right = asNumber(calculation[2], currentAcc)
    return mathematicalOperators[operator](left, right)

  left = -asNumber(calculation[0], currentAcc)
  right = asNumber(calculation[2], currentAcc)
  return mathematicalOperators[operator](left, right)

def splitRange(valueRange: tuple[int, int], condition: list[str], expected: bool):
  low, high = valueRange
  lowMatches = checkCondition(condition, low) == expected
  highMatches = checkCondition(condition, high) == expected

  if lowMatches == highMatches:
    return (low, high) if lowMatches else None

  left, right = low, high
  while left < right:
    middle = (left + right) // 2
    if (checkCondition(condition, middle) == expected) == lowMatches:
      left = middle + 1
    else:
      right = middle
  return (low, left - 1) if lowMatches else (left, high)

def mergeRanges(valueRanges: list[tuple[int, int]]):
  merged: list[tuple[int, int]] = []
  for low, high in sorted(valueRanges):
    if merged and low <= merged[-1][1] + 1:
      merged[-1] = (merged[-1][0], max(merged[-1][1], high))
    else:
      merged.append((low, high))
  return merged

rules = []

valueRanges = [(2026, 2026)]

for row in rows:
  usablePart = row[row.index("= ")+2::]
  condition = None
  calculation = usablePart.split(" ")
  if " if " in usablePart:
    parts = usablePart.split(" if ")
    calculation = parts[0].split(" ")
    condition = parts[1].split(" ")
  rules.insert(0, (calculation, condition))

stepsLeft = len(rules)
for rule in rules:
  calculation, condition = rule
  newValueRanges = []
  for low, high in valueRanges:
    # Reverse the calculation; subtraction can reverse the order of endpoints.
    endpoints = (calculateValue(calculation, low), calculateValue(calculation, high))
    calculatedRange = (min(endpoints), max(endpoints))
    if condition is not None:
      calculatedRange = splitRange(calculatedRange, condition, True)
      unchangedRange = splitRange((low, high), condition, False)
      if calculatedRange is not None:
        newValueRanges.append(calculatedRange)
      if unchangedRange is not None:
        newValueRanges.append(unchangedRange)
    else:
      newValueRanges.append(calculatedRange)
  valueRanges = mergeRanges(newValueRanges)
  print("steps left", stepsLeft)
  valueCount = 0
  for v in valueRanges:
    valueCount += v[1] - v[0] + 1
  print("value count", valueCount)
  sys.stdout.flush()
  stepsLeft -= 1
