from __future__ import annotations
import sys
import math
import itertools

content = sys.argv[1]

rows = content.splitlines()

acc = 2026

def asNumber(val: str):
  if (val == "acc"):
    return acc
  return int(val)

mathematicalOperators = {
  "+": lambda a, b: a + b,
  "-": lambda a, b: a - b,
  "*": lambda a, b: a * b,
  "/": lambda a, b: a / b,
}

logicalOperators = {
  "<": lambda a, b: a < b,
  ">": lambda a, b: a > b,
}

def checkCondition(condition: list[str]):
  if condition is None:
    return True
  left = asNumber(condition[0])
  operator = condition[1]
  right = asNumber(condition[2])
  return logicalOperators[operator](left, right)

def calculateValue(calculation: list[str]):
  left = asNumber(calculation[0])
  operator = calculation[1]
  right = asNumber(calculation[2])
  return mathematicalOperators[operator](left, right)

for row in rows:
  usablePart = row[row.index("= ")+2::]
  condition = None
  calculation = usablePart.split(" ")
  if " if " in usablePart:
    parts = usablePart.split(" if ")
    calculation = parts[0].split(" ")
    condition = parts[1].split(" ")
  print (calculation, condition)
  if checkCondition(condition):
    acc = calculateValue(calculation)

print(acc)
