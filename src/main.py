from collections import Counter
from pathlib import Path

import ifcopenshell
from audit import audit_elements
from report import write_report


def main():

    # Locate project folder
    project = Path(__file__).resolve().parent.parent

    # Load building model
    model_path = project / "models" / "duplex.ifc"
    model = ifcopenshell.open(str(model_path))

    # Define component categories
    categories = [
        "IfcWall",
        "IfcDoor",
        "IfcWindow",
        "IfcSpace",
        "IfcBuildingStorey",
        "IfcStair",
        "IfcRoof",
        "IfcSlab"
    ]

    print("\n========== MODELAUDIT ==========")
    print(f"IFC Version: {model.schema}")

    # Collect building components
    elements = []

    for category in categories:

        objects = model.by_type(category)
        elements.extend(objects)

        print(f"{category}: {len(objects)}")

    # Run automated audit
    issues = audit_elements(elements)

    # Calculate statistics
    counts = Counter(
        issue["severity"] for issue in issues
    )

    messages = Counter(
        issue["message"] for issue in issues
    )

    affected = len({
        issue["step_id"] for issue in issues
    })

    # Display audit results
    print("\n========== AUDIT RESULTS ==========")
    print(f"Elements inspected: {len(elements)}")
    print(f"Affected elements: {affected}")
    print(f"Unaffected elements: {len(elements) - affected}")
    print(f"Total findings: {len(issues)}")

    if elements:
        print(f"Percentage affected: {affected / len(elements):.2%}")

    # Display severity
    print("\n========== SEVERITY ==========")
    print(f"Errors: {counts['ERROR']}")
    print(f"Warnings: {counts['WARNING']}")
    print(f"Info: {counts['INFO']}")

    # Display common findings
    print("\n========== TOP 10 FINDINGS ==========")

    for message, count in messages.most_common(10):
        print(f"{count}x - {message}")

    # Display errors and warnings
    print("\n========== ERRORS & WARNINGS ==========")

    for issue in issues:

        if issue["severity"] in ("ERROR", "WARNING"):

            print(
                f"{issue['severity']} | "
                f"{issue['type']} | "
                f"{issue['name']} | "
                f"{issue['message']}"
            )

    if counts["ERROR"] + counts["WARNING"] == 0:
        print("No errors or warnings detected.")

    # Generate Excel report
    print("\n========== GENERATING REPORT ==========")

    report_path = project / "reports" / "Duplex-Audit.xlsx"

    write_report(
        report_path,
        model_path.name,
        model.schema,
        elements,
        issues
    )

    print("\n========== AUDIT COMPLETE ==========")


if __name__ == "__main__":
    main()