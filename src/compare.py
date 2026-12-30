from collections import defaultdict
from math import isclose
from ifcopenshell.util.unit import calculate_unit_scale


def compare_models(original, revised, categories):

    changes = []

    def collect(model):

        objects = defaultdict(list)

        for category in categories:

            for element in model.by_type(category):

                guid = element.GlobalId

                if guid and guid.strip():
                    objects[guid].append(element)

        return objects

    old = collect(original)
    new = collect(revised)

    old_scale = calculate_unit_scale(original)
    new_scale = calculate_unit_scale(revised)

    all_ids = sorted(set(old) | set(new))

    for guid in all_ids:

        before = old.get(guid, [])
        after = new.get(guid, [])

        element = (before or after)[0]

        def record(change, previous, current):

            changes.append({
                "Component": element.is_a(),
                "Name": element.Name or "Unnamed",
                "Change": change,
                "Original": str(previous),
                "Revised": str(current),
                "Global ID": guid
            })

        if len(before) > 1 or len(after) > 1:

            record(
                "Duplicate ID - review required",
                len(before),
                len(after)
            )
            continue

        if not before:

            record("New ID", "Absent", "Present")
            continue

        if not after:

            record("Missing ID", "Present", "Absent")
            continue

        a = before[0]
        b = after[0]

        if a.is_a() != b.is_a():

            record("Type changed", a.is_a(), b.is_a())

        if a.Name != b.Name:

            record(
                "Name changed",
                a.Name or "Missing",
                b.Name or "Missing"
            )

        for field in ["OverallWidth", "OverallHeight"]:

            x = getattr(a, field, None)
            y = getattr(b, field, None)

            if x is not None:
                x = x * old_scale

            if y is not None:
                y = y * new_scale

            if x is None and y is None:
                continue

            if x is not None and y is not None:

                if isclose(x, y, abs_tol=0.000001):
                    continue

            record(
                field,
                f"{x:.4f} m" if x is not None else "Missing",
                f"{y:.4f} m" if y is not None else "Missing"
            )

    return changes