import sys
content = sys.argv[1]

row = [char for line in content.splitlines() for char in line]

output = 0
print(row)

for repeatLength in range(1, len(row) + 1):
  pattern = ["?"] * repeatLength
  valid = True
  for i in range(len(row)):
    char = row[i]
    patternChar = pattern[i % repeatLength]
    if (patternChar == "?" and char != "?"):
      pattern[i % repeatLength] = char
    elif (patternChar != "?" and char != "?" and patternChar != char):
      valid = False
      break
  if valid:
    output += repeatLength
    break

print(output)
