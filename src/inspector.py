import streamlit as st
from ifcopenshell.util.unit import calculate_unit_scale


def inspect_component(model, elements, issues):


    st.subheader("Component Inspector")

    st.caption(
        "Select a component to investigate its "
        "properties and inspection findings."
    )

    affected = {
        issue["step_id"] for issue in issues
    }

    only_issues = st.checkbox(
        "Only show components with findings",
        value=True
    )

    available = [
        obj for obj in elements
        if not only_issues or obj.id() in affected
    ]

    if not available:
        st.success("No matching components.")
        return None

    options = {
        obj.id(): obj for obj in available
    }


    def label(number):
        obj = options[number]

        kind = obj.is_a().removeprefix("Ifc")
        kind = kind.replace("StandardCase", "")

        name = obj.Name or "Unnamed"

        name = name.replace("Basic Wall:", "")
        name = name.replace("M_", "")
        name = name.replace("_", " ")
        name = name.split(":")[0]

        if len(name) > 42:
            name = name[:42].rstrip() + "..."

        return f"#{number} | {kind} | {name}"

    selected = st.selectbox(
        "Select component",
        list(options.keys()),
        format_func=label
    )

    obj = options[selected]

    findings = [
        issue for issue in issues
        if issue["step_id"] == selected
    ]

    left, right = st.tabs(["Details", "Findings"])

    with left:

        st.subheader("Component Details")

        st.write("**Component type**")
        st.write(obj.is_a())

        st.write("**Name**")
        st.write(obj.Name or "Missing")

        st.write("**Global ID**")
        st.code(obj.GlobalId or "Missing")

        st.write("**STEP ID**")
        st.write(obj.id())

        scale = calculate_unit_scale(model)

        if obj.is_a("IfcDoor") or obj.is_a("IfcWindow"):

            width = obj.OverallWidth
            height = obj.OverallHeight

            a, b = st.columns(2)

            a.metric(
                "Width",
                f"{width * scale:.3f} m"
                if width is not None
                else "Missing"
            )

            b.metric(
                "Height",
                f"{height * scale:.3f} m"
                if height is not None
                else "Missing"
            )

    with right:

        st.subheader("Inspection Results")

        recommendations = {
            "Invalid width": "Verify the width is positive.",
            "Invalid height": "Verify the height is positive.",
            "Missing width": "Provide the component width.",
            "Missing height": "Provide the component height.",
            "Missing name": "Assign a descriptive name.",
            "Duplicate Global ID": "Assign unique identifiers.",
            "Missing spatial assignment": "Verify building location.",
            "No material assignment found": "Review material requirements."
        }

        if not findings:
            st.success("No selected findings.")

        for finding in findings:

            message = finding["message"]
            severity = finding["severity"]

            if severity == "ERROR":
                st.error(message)

            elif severity == "WARNING":
                st.warning(message)

            else:
                st.info(message)

            suggestion = recommendations.get(
                message,
                "Review whether this property is required."
            )

            st.caption(suggestion)

    return selected