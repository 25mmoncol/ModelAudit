import ifcopenshell
from pathlib import Path

project = Path(__file__).resolve().parent.parent

original = project / "models" / "duplex.ifc"
modified = project / "models" / "test_building.ifc"

model = ifcopenshell.open(str(original))

doors = model.by_type("IfcDoor")
windows = model.by_type("IfcWindow")
walls = model.by_type("IfcWall")

# Mistake 1: Negative door width
doors[0].OverallWidth = -1.0

# Mistake 2: Missing door height
doors[1].OverallHeight = None

# Mistake 3: Missing window name
windows[0].Name = None

# Mistake 4: Duplicate wall identification
walls[1].GlobalId = walls[0].GlobalId

# Mistake 5: Zero window width
windows[1].OverallWidth = 0.0

# Save as a separate building
model.write(str(modified))

print("Test building successfully created.")
print("Five deliberate mistakes introduced.")
print(f"Saved to: {modified}")