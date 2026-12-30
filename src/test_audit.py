import unittest
import ifcopenshell

from pathlib import Path
from collections import Counter
from audit import audit_elements
from compare import compare_models


class ModelAuditTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        project = Path(__file__).resolve().parent.parent

        cls.original = ifcopenshell.open(
            str(project / "models" / "duplex.ifc")
        )

        cls.modified = ifcopenshell.open(
            str(project / "models" / "test_building.ifc")
        )

        cls.categories = [
            "IfcWall", "IfcDoor", "IfcWindow",
            "IfcSpace", "IfcBuildingStorey",
            "IfcStair", "IfcRoof", "IfcSlab"
        ]

        cls.elements = []

        for category in cls.categories:
            cls.elements.extend(
                cls.modified.by_type(category)
            )

        cls.issues = audit_elements(cls.elements)

        cls.counts = Counter(
            i["severity"] for i in cls.issues
        )

        cls.messages = Counter(
            i["message"] for i in cls.issues
        )

    def test_component_count(self):
        self.assertEqual(len(self.elements), 144)

    def test_error_count(self):
        self.assertEqual(self.counts["ERROR"], 4)

    def test_warning_count(self):
        self.assertEqual(self.counts["WARNING"], 2)

    def test_duplicate_ids(self):
        self.assertEqual(
            self.messages["Duplicate Global ID"], 2
        )

    def test_invalid_widths(self):
        self.assertEqual(
            self.messages["Invalid width"], 2
        )

    def test_missing_height(self):
        self.assertEqual(
            self.messages["Missing height"], 1
        )

    def test_missing_name(self):
        self.assertEqual(
            self.messages["Missing name"], 1
        )

    def test_identical_models(self):

        changes = compare_models(
            self.original,
            self.original,
            self.categories
        )

        self.assertEqual(len(changes), 0)

    def test_modified_models(self):

        changes = compare_models(
            self.original,
            self.modified,
            self.categories
        )

        self.assertEqual(len(changes), 6)


if __name__ == "__main__":
    unittest.main(verbosity=2)