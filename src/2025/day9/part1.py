import sys
import heapq

content = sys.argv[1]

lines = content.split("\n")

def getArea(pointA, pointB):
  return (1 + abs(pointA[0] - pointB[0])) * (1 + abs(pointA[1] - pointB[1]))

area = 0

indexA = 0
for line in lines:
  if (not line.strip()):
    continue
  point = line.split(",")
  point = (int(point[0]), int(point[1]))
  for otherLine in lines[indexA + 1:]:
    if (not otherLine.strip()):
      continue
    otherPoint = otherLine.split(",")
    otherPoint = (int(otherPoint[0]), int(otherPoint[1]))
    area = max(area, getArea(point, otherPoint))
  indexA += 1

print("result:", area)
