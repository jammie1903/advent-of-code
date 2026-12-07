import sys
content = sys.argv[1]

rows = content.splitlines()

output = 0

def append(a: int, b: int):
  stringVal = str(a) + str(b)
  return int(stringVal)

def multiply(a: int, b: int):
  return a * b

def divide(a: int, b: int):
  return a // b

def replace(a: int, b: int, c: int):
  stringVal = str(a).replace(str(b), str(c))
  return int(stringVal)

# Converts a number to its octal representation
def octal(a: int):
  return int(oct(a)[2:])

def backspace(a: int):
  stringVal = str(a)
  stringVal = stringVal[:-1]
  return int(stringVal) if stringVal else 0

def pressButton(val: int, paddedButton: str):
  button = paddedButton[1:-1]
  print(button)
  import re
  if re.match(r"^\d+$", button):
    return append(val, int(button))
  if re.match(r"^\*\d+$", button):
    return multiply(val, int(button[1:]))
  if re.match(r"^\/\d+$", button):
    return divide(val, int(button[1:]))
  if re.match(r"^\d+\-\>\d+$", button):
    parts = button.split("->")
    return replace(val, int(parts[0]), int(parts[1]))
  if button == "oct":
    return octal(val)
  if button == "bksp":
    return backspace(val)
  raise ValueError(f"Unknown button: {button}")



for row in rows:
  buttons = row.split(" ")
  print(buttons)
  uniqueNumbers = set([0])
  newUniqueNumbers = set([0])
  while (len(newUniqueNumbers) > 0):
    numbersToCheck = newUniqueNumbers
    newUniqueNumbers = set()
    for button in buttons:
      for unique in numbersToCheck:
        newValue = pressButton(unique, button)
        if newValue < 10000 and newValue not in uniqueNumbers:
          newUniqueNumbers.add(newValue)
    uniqueNumbers.update(newUniqueNumbers)

  print(uniqueNumbers)
  output = 0

  for number in uniqueNumbers:
    output += number

  print(output)
