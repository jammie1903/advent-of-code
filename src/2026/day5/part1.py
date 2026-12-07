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

uniqueNumbers = set()

for row in rows:
  buttons = row.split(" ")
  print(buttons)
  for buttonX in buttons:
    value = pressButton(0, buttonX)
    for buttonY in buttons:
      value2 = pressButton(value, buttonY)
      for buttonZ in buttons:
        value3 = pressButton(value2, buttonZ)
        uniqueNumbers.add(value3)

  print(uniqueNumbers)

  output = 0

for number in uniqueNumbers:
  output += number

print(output)
