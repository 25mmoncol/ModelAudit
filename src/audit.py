from collections import Counter

import ifcopenshell.util.element as util


def audit_elements(elements):
    issues = []
    id_counts = Counter(obj.GlobalId for obj in elements if obj.GlobalId)

    for element in elements:
        guid = element.GlobalId

        def add_issue(severity, message):
            issues.append({
                "id": guid,
                "step_id": element.id(),
                "type": element.is_a(),
                "name": element.Name or "Unnamed",
                "severity": severity,
                "message": message,
            })

        # Names and identifiers
        if not (element.Name or "").strip():
            add_issue("WARNING", "Missing name")
        if not (guid or "").strip():
            add_issue("ERROR", "Missing Global ID")
        elif id_counts[guid] > 1:
            add_issue("ERROR", "Duplicate Global ID")

        # Spatial and material assignments for physical components
        if element.is_a("IfcElement"):
            if util.get_container(element) is None:
                add_issue("WARNING", "Missing spatial assignment")
            if util.get_material(element) is None:
                add_issue("INFO", "No material assignment found")

        # Door and window dimensions
        if element.is_a("IfcDoor") or element.is_a("IfcWindow"):
            for label, value in (("width", element.OverallWidth),
                                 ("height", element.OverallHeight)):
                if value is None:
                    add_issue("WARNING", f"Missing {label}")
                elif value <= 0:
                    add_issue("ERROR", f"Invalid {label}")

        # Empty text and possible placeholder values
        for group, values in util.get_psets(element).items():
            for key, value in values.items():
                if key == "id" or not isinstance(value, str):
                    continue
                if not value.strip():
                    add_issue("INFO", f"Empty property: {group}.{key}")
                elif key.strip().lower() == value.strip().lower():
                    add_issue("INFO", f"Possible placeholder: {group}.{key}")

    return issues
