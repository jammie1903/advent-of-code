import sys
from functools import lru_cache

content = sys.argv[1]
rows = content.splitlines()

seed = None
passwordStart = None
passwordLength = None

for row in rows:
  if row.startswith("Seed: "):
    seed = row[len("Seed: "):]
  elif row.startswith("Password start: "):
    passwordStart = int(row[len("Password start: "):])
  elif row.startswith("Password length: "):
    passwordLength = int(row[len("Password length: "):])

passwordStart += 100000000000000


def findChunk(position: int) -> int:
  low = 1
  high = position

  while low < high:
    middle = (low + high) // 2
    lengthAtMiddle = len(seed) + middle * (middle + 1) // 2
    if lengthAtMiddle < position:
      low = middle + 1
    else:
      high = middle

  return low


@lru_cache(maxsize=None)
def charAt(position: int) -> str:
  if position <= len(seed):
    return seed[position - 1]

  chunk = findChunk(position)
  previousLength = len(seed) + (chunk - 1) * chunk // 2
  chunkOffset = position - previousLength - 1

  # Chunk k contains the reversed version of positions k through 2k-1
  # of the seed as it existed before chunk k was appended.
  sourcePosition = 2 * chunk - 1 - chunkOffset
  return charAt(sourcePosition)


password = ''.join(
  charAt(position)
  for position in range(passwordStart, passwordStart + passwordLength)
)

print("OUTPUT:", password)

