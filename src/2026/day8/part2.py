import re
import sys
content = sys.argv[1]

rows = content.splitlines()

seed = None
passwordStart = None
passwordLength = None

# Seed: abcde
# Password start: 60
# Password length: 8
for row in rows:
  if row.startswith("Seed: "):
    seed = row[len("Seed: "):]
  elif row.startswith("Password start: "):
    passwordStart = int(row[len("Password start: "):])
  elif row.startswith("Password length: "):
    passwordLength = int(row[len("Password length: "):])

requiredLength = passwordStart + passwordLength


chunk = 1
y = chunk

while y < requiredLength:
  chunk+=1
  y += chunk

print (y, chunk)

x = 1
while len(seed) <= chunk + passwordLength:
  subset = seed[x-1: x-1+x]
  reversedSubset = subset[::-1]
  seed = seed + reversedSubset
  x += 1

print("OUTPUT:", seed)
# print("OUTPUT:", seed[-chunk:-(chunk-passwordLength)][::-1])

