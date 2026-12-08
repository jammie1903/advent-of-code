import sys
content = sys.argv[1]

rows = content.splitlines()

allLights = dict()

class Light:
  def __init__(self, id):
    self.id = id
    self.linkedLights: list[str] = []

  def linkLight(self, lightId: str):
    if lightId not in self.linkedLights:
      self.linkedLights.append(lightId)

  def deleteLight(self):
    for linkedLight in self.linkedLights:
      if linkedLight in allLights:
        allLights[linkedLight].linkedLights.remove(self.id)
    del allLights[self.id]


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

while (len(allLights) > 1):
  toDelete = []
  for light in list(allLights.values()):
    if len(light.linkedLights) < 4:
      toDelete.append(light)

  for light in toDelete:
    light.deleteLight()

print(list(allLights.keys())[0])
