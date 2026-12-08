from __future__ import annotations

import sys
content = sys.argv[1]

rows = content.splitlines()

allLights: dict[str, Light] = dict()

class Light:
  def __init__(self, id):
    self.id = id
    self.linkedLights: list[str] = []
    self.coords: tuple[int, int] | None = None
    self.up: Light | None = None
    self.down: Light | None = None
    self.left: Light | None = None
    self.right: Light | None = None

  def rotateCoords(self):
    if self.coords is not None:
      x, y = self.coords
      self.coords = (y, -x)

  def linkLight(self, lightId: str):
    if lightId not in self.linkedLights:
      self.linkedLights.append(lightId)

  def directLinkUp(self, light: Light):
    if (light.id not in self.linkedLights):
      raise ValueError(f"Cannot directly link {self.id} to {light.id} as they are not linked")
    if self.coords is None :
      raise ValueError(f"Cannot directly link {self.id} to {light.id} as self.coords is None")
    self.up = light
    light.down = self
    if (self.coords is not None and light.coords is not None):
      if self.coords[0] != light.coords[0] or self.coords[1] != light.coords[1] - 1:
        raise ValueError(f"Coordinates of {self.id} and {light.id} are not consistent for a direct up link. {self.coords} vs {light.coords}")
    light.coords = (self.coords[0], self.coords[1] + 1)


  def directLinkDown(self, light: Light):
    if (light.id not in self.linkedLights):
      raise ValueError(f"Cannot directly link {self.id} to {light.id} as they are not linked")
    if self.coords is None :
      raise ValueError(f"Cannot directly link {self.id} to {light.id} as self.coords is None")
    self.down = light
    light.up = self
    if (self.coords is not None and light.coords is not None):
      if self.coords[0] != light.coords[0] or self.coords[1] != light.coords[1] + 1:
        raise ValueError(f"Coordinates of {self.id} and {light.id} are not consistent for a direct down link. {self.coords} vs {light.coords}")
    light.coords = (self.coords[0], self.coords[1] - 1)

  def directLinkLeft(self, light: Light):
    if (light.id not in self.linkedLights):
      raise ValueError(f"Cannot directly link {self.id} to {light.id} as they are not linked")
    if self.coords is None :
      raise ValueError(f"Cannot directly link {self.id} to {light.id} as self.coords is None")
    self.left = light
    light.right = self
    if (self.coords is not None and light.coords is not None):
      if self.coords[0] != light.coords[0] + 1 or self.coords[1] != light.coords[1]:
        raise ValueError(f"Coordinates of {self.id} and {light.id} are not consistent for a direct left link. {self.coords} vs {light.coords}")
    light.coords = (self.coords[0] - 1, self.coords[1])

  def directLinkRight(self, light: Light):
    if (light.id not in self.linkedLights):
      raise ValueError(f"Cannot directly link {self.id} to {light.id} as they are not linked")
    if self.coords is None :
      raise ValueError(f"Cannot directly link {self.id} to {light.id} as self.coords is None")
    self.right = light
    light.left = self
    if (self.coords is not None and light.coords is not None):
      if self.coords[0] != light.coords[0] - 1 or self.coords[1] != light.coords[1]:
        raise ValueError(f"Coordinates of {self.id} and {light.id} are not consistent for a direct right link. {self.coords} vs {light.coords}")
    light.coords = (self.coords[0] + 1, self.coords[1])

  def deleteLight(self):
    for linkedLight in self.linkedLights:
      if linkedLight in allLights:
        allLights[linkedLight].linkedLights.remove(self.id)
    del allLights[self.id]

  def unassignedLights(self):
    unassigned = []
    for linkedLight in self.linkedLights:
      if linkedLight in allLights and allLights[linkedLight].coords is None:
        unassigned.append(linkedLight)
    return unassigned

  def print(self):
    print(f"Light {self.id}: coords={self.coords}, linkedLights={self.linkedLights}, up={self.up.id if self.up else None}, down={self.down.id if self.down else None}, left={self.left.id if self.left else None}, right={self.right.id if self.right else None}")




def reset():
  global allLights
  allLights = dict()
  for row in rows:
    light, linkedLights = row.split("-")
    linkedLights = linkedLights.split(",")
    if light not in allLights:
      allLights[light] = Light(light)
    for linkedLight in linkedLights:
      if linkedLight not in allLights:
        allLights[linkedLight] = Light(linkedLight)
      allLights[light].linkLight(linkedLight)
      allLights[linkedLight].linkLight(light)

reset()

while (len(allLights) > 1):
  toDelete = []
  for light in list(allLights.values()):
    if len(light.linkedLights) < 4:
      toDelete.append(light)

  for light in toDelete:
    light.deleteLight()

middle = list(allLights.keys())[0]

reset()
allLights[middle].coords = (0, 0)
# toCheck = [allLights[middle]]

for light in allLights.values():
  if light != allLights[middle] and len(set(allLights[middle].linkedLights) & set(light.linkedLights)) == 2:
    neighbour1, neighbour2 = set(allLights[middle].linkedLights) & set(light.linkedLights)
    allLights[middle].directLinkUp(allLights[neighbour1])
    allLights[middle].directLinkLeft(allLights[neighbour2])
    allLights[neighbour2].directLinkUp(light)
    allLights[neighbour1].directLinkLeft(light)
    # toCheck.append(light)
    break

for light in allLights.values():
  light.print()

changeMade = True
while changeMade:
  changeMade = False
  for light in allLights.values():
    unassigned = light.unassignedLights()
    if ((len(unassigned) == 1 and len(light.linkedLights) >= 3) or (len(unassigned) <= 2 and len(light.linkedLights) == 4)):
      # has unassigned lights that we can figure out

      for unassignedLight in unassigned:
        if light.left is not None and light.up is not None and light.right is None:
          sharedNeighbours = set(light.up.linkedLights) & set(allLights[unassignedLight].linkedLights)
          if len(sharedNeighbours) == 2:
            print(f"Linking {light.id} right to {unassignedLight}")
            sharedNeighbour = list(sharedNeighbours - {light.id})[0]
            light.directLinkRight(allLights[unassignedLight])
            allLights[unassignedLight].directLinkUp(allLights[sharedNeighbour])
            allLights[sharedNeighbour].directLinkLeft(light.up)
            changeMade = True
            continue

        if light.up is not None and light.right is not None and light.down is None:
          sharedNeighbours = set(light.right.linkedLights) & set(allLights[unassignedLight].linkedLights)
          if len(sharedNeighbours) == 2:
            print(f"Linking {light.id} down to {unassignedLight}")
            sharedNeighbour = list(sharedNeighbours - {light.id})[0]
            light.directLinkDown(allLights[unassignedLight])
            allLights[unassignedLight].directLinkRight(allLights[sharedNeighbour])
            allLights[sharedNeighbour].directLinkUp(light.right)
            changeMade = True
            continue

        if light.right is not None and light.down is not None and light.left is None:
          sharedNeighbours = set(light.down.linkedLights) & set(allLights[unassignedLight].linkedLights)
          if len(sharedNeighbours) == 2:
            print(f"Linking {light.id} left to {unassignedLight}")
            sharedNeighbour = list(sharedNeighbours - {light.id})[0]
            light.directLinkLeft(allLights[unassignedLight])
            allLights[unassignedLight].directLinkDown(allLights[sharedNeighbour])
            allLights[sharedNeighbour].directLinkRight(light.down)
            changeMade = True
            continue

        if light.down is not None and light.left is not None and light.up is None:
          sharedNeighbours = set(light.left.linkedLights) & set(allLights[unassignedLight].linkedLights)
          if len(sharedNeighbours) == 2:
            print(f"Linking {light.id} up to {unassignedLight}")
            sharedNeighbour = list(sharedNeighbours - {light.id})[0]
            light.directLinkUp(allLights[unassignedLight])
            allLights[unassignedLight].directLinkLeft(allLights[sharedNeighbour])
            allLights[sharedNeighbour].directLinkDown(light.left)
            changeMade = True
            continue



for light in allLights.values():
  if (light.coords is None):
    light.print()

minX = min(light.coords[0] for light in allLights.values())
minY = min(light.coords[1] for light in allLights.values())

for light in allLights.values():
  light.coords = (light.coords[0] - minX, light.coords[1] - minY)

maxX = max(light.coords[0] for light in allLights.values())
maxY = max(light.coords[1] for light in allLights.values())

print(maxX, maxY)

allLights["1"].print()
allLights["2"].print()
allLights["3"].print()

expected1Pos = (47, 30)
expected2Pos = (29, 59)

expectedDifference = (expected2Pos[0] - expected1Pos[0], expected2Pos[1] - expected1Pos[1])

while (allLights["2"].coords[0] - allLights["1"].coords[0], allLights["2"].coords[1] - allLights["1"].coords[1]) != expectedDifference:
  diff = allLights["2"].coords[0] - allLights["1"].coords[0], allLights["2"].coords[1] - allLights["1"].coords[1]
  print(f"Current difference: {diff}, expected: {expectedDifference}")
  for light in allLights.values():
    light.rotateCoords()

print("rotated")

requiredTranslate = (expected1Pos[0] - allLights["1"].coords[0], expected1Pos[1] - allLights["1"].coords[1])
for light in allLights.values():
  light.coords = (light.coords[0] + requiredTranslate[0], light.coords[1] + requiredTranslate[1])

allLights["1"].print()
allLights["2"].print()
allLights["3"].print()
allLights["2026"].print()

