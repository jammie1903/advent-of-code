import sys
content = sys.argv[1]

rows = content.splitlines()

counts = dict()

for value in rows:
  if (counts.get(value) is None):
    counts[value] = 0
  counts[value] += 1

biggestCounts = []

maxLargestCounts = 3

for value, count in counts.items():
  if (len(biggestCounts) < maxLargestCounts or count < biggestCounts[maxLargestCounts - 1][1]):
    if (len(biggestCounts) == maxLargestCounts):
      biggestCounts.pop()
    biggestCounts.append((value, count))
    biggestCounts = sorted(biggestCounts, key=lambda x: x[1], reverse=False)[:maxLargestCounts]


print("result", biggestCounts)

output = 1
for value, count in biggestCounts:
  output *= int(value)
print("output", output)
sys.stdout.flush()
