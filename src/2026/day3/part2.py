import sys
content = sys.argv[1]

rows = content.splitlines()

totalSquares = 0

index = 0

for row1 in range(len(rows)):
  for column1 in range(len(rows[row1])):
    if (rows[row1][column1] == "#"):
      for row2 in range(row1 + 1, len(rows)):
        for column2 in range(column1, len(rows[row1])):
          if (rows[row2][column2] == "#"):
            xDiff = column2 - column1
            yDiff = row2 - row1
            point3 = (column1 - yDiff, row1 + xDiff)
            point4 = (column2 - yDiff, row2 + xDiff)
            if (0 <= point3[1] < len(rows) and 0 <= point3[0] < len(rows[row1]) and 0 <= point4[1] < len(rows) and 0 <= point4[0] < len(rows[row1])):
              if (rows[point3[1]][point3[0]] == "#" and rows[point4[1]][point4[0]] == "#"):
                totalSquares += 1


print(totalSquares)

