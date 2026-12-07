import sys
content = sys.argv[1]

rows = content.splitlines()

totalSquares = 0

index = 0

for row1 in range(len(rows)):
  for column1 in range(len(rows[row1])):
    if (rows[row1][column1] == "#"):
      for column2 in range(column1 + 1, len(rows[row1])):
        if (rows[row1][column2] == "#"):
          row2 = row1 + (column2 - column1)
          if (len(rows) > row2 and rows[row2][column1] == "#" and rows[row2][column2] == "#"):
            totalSquares += 1



print(totalSquares)

