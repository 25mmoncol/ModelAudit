from inspector import inspect_component

import streamlit as st
import pandas as pd
import plotly.express as px
import ifcopenshell

from pathlib import Path
from tempfile import TemporaryDirectory
from collections import Counter
from audit import audit_elements

st.set_page_config(
    page_title="ModelAudit",
    page_icon="🏗️",
    layout="wide"
)

project = Path(__file__).resolve().parent.parent

st.sidebar.title("ModelAudit")
st.sidebar.caption("Building Quality Assurance")
st.sidebar.divider()

uploaded = st.sidebar.file_uploader(
    "Upload building model",
    type=["ifc"]
)

try:
    if uploaded is not None:
        with TemporaryDirectory() as folder:
            path = Path(folder) / "model.ifc"
            path.write_bytes(uploaded.getvalue())
            model = ifcopenshell.open(str(path))
        name = uploaded.name
    else:
        path = project / "models" / "duplex.ifc"
        model = ifcopenshell.open(str(path))
        name = "duplex.ifc"

except Exception as error:
    st.error(f"Unable to open model: {error}")
    st.stop()

st.sidebar.divider()
st.sidebar.write("**Current model**")
st.sidebar.text(name)
st.sidebar.caption(f"Schema: {model.schema}")

categories = [
    "IfcWall", "IfcDoor", "IfcWindow",
    "IfcSpace", "IfcBuildingStorey",
    "IfcStair", "IfcRoof", "IfcSlab"
]

elements = []
inventory = {}

for category in categories:
    objects = model.by_type(category)
    elements.extend(objects)
    inventory[category[3:]] = len(objects)

if not elements:
    st.warning("No supported components found.")
    st.stop()

# Custom inspection settings
st.sidebar.divider()

st.sidebar.subheader("Inspection Settings")

mode = st.sidebar.selectbox(
    "Inspection mode",
    ["Standard", "Detailed", "Custom"]
)

if mode == "Custom":
    with st.sidebar.expander("Configure checks", expanded=True):
        include_placeholders = st.checkbox("Placeholder values")
        include_empty = st.checkbox("Empty properties")
        include_materials = st.checkbox("Missing materials")
        include_spatial = st.checkbox("Missing spatial assignments", True)
        include_names = st.checkbox("Missing component names", True)

else:
    include_placeholders = mode == "Detailed"
    include_empty = mode == "Detailed"
    include_materials = mode == "Detailed"
    include_spatial = True
    include_names = True

    if mode == "Standard":
        st.sidebar.caption("Essential component quality checks.")
    else:
        st.sidebar.caption("All available inspection checks.")

st.markdown("""
<style>
.block-container {
    padding-top: 3rem;
    padding-bottom: 2rem;
}

button[data-baseweb="tab"] {
    padding: 12px 24px;
}

button[data-baseweb="tab"] p {
    font-size: 17px;
    font-weight: 600;
}

[data-testid="stMetric"] {
    background-color: #151F32;
    border-radius: 12px;
    padding: 20px;
}

[data-testid="stMetricValue"] {
    color: #2DD4BF;
}

[data-testid="stSidebar"] hr {
    margin: 12px 0;
}
</style>
""", unsafe_allow_html=True)

# Run all inspections
all_issues = audit_elements(elements)

# Apply selected inspection settings
issues = []

for issue in all_issues:

    message = issue["message"]

    if not include_placeholders:
        if message.startswith("Possible placeholder"):
            continue

    if not include_empty:
        if message.startswith("Empty property"):
            continue

    if not include_materials:
        if message == "No material assignment found":
            continue

    if not include_spatial:
        if message == "Missing spatial assignment":
            continue

    if not include_names:
        if message == "Missing name":
            continue

    issues.append(issue)

st.sidebar.caption(
    f"{len(all_issues) - len(issues):,} findings excluded"
)

df = pd.DataFrame(issues)

counts = Counter(i["severity"] for i in issues)
affected = len({i["step_id"] for i in issues})


overview, findings, explorer, compare_page = st.tabs([
    "Overview",
    "Findings",
    "3D Explorer",
    "Compare"
])



with overview:
    st.title("Inspection Overview")
    st.caption(f"{name}  |  {model.schema}")

    errors = counts["ERROR"]
    warnings = counts["WARNING"]
    information = counts["INFO"]

    if errors:
        st.error(
            f"Review required — {errors:,} errors "
            f"and {warnings:,} warnings detected."
        )
    elif warnings:
        st.warning(
            f"Review recommended — {warnings:,} warnings detected."
        )
    elif information:
        st.info(
            "No errors or warnings detected. "
            "Informational findings are available."
        )
    else:
        st.success(
            "No findings detected under the selected checks."
        )

    a, b, c, d = st.columns(4)

    a.metric("Components inspected", f"{len(elements):,}")
    b.metric("Affected components", f"{affected:,}")
    c.metric("Total findings", f"{len(issues):,}")
    d.metric("Without findings", f"{len(elements)-affected:,}")

    st.write("")

    left, right = st.columns([3, 2])

    with left:
        st.subheader("Building Inventory")


        fig = px.bar(
            x=list(inventory.keys()),
            y=list(inventory.values()),
            labels={"x": "", "y": "Quantity"},
            text_auto=True
        )

        fig.update_traces(marker_color="#14B8A6")

        fig.update_layout(
            height=380,
            margin=dict(t=30, b=20)
        )

        st.plotly_chart(fig, width="stretch")


    with right:
        st.subheader("Findings by Severity")

        if issues:
            chart = px.pie(
                names=["Errors", "Warnings", "Information"],
                values=[errors, warnings, information],
                hole=0.68,
                color=["Errors", "Warnings", "Information"],
                color_discrete_map={
                    "Errors": "#F43F5E",
                    "Warnings": "#FBBF24",
                    "Information": "#3B82F6"
                }
            )

            chart.update_traces(
                textinfo="percent",
                sort=False
            )

            chart.update_layout(
                height=340,
                margin=dict(t=20,b=20,l=10,r=10),
                legend=dict(
                    orientation="h",
                    x=0.5,
                    xanchor="center",
                    y=-0.1
                )
            )

            chart.add_annotation(
                text=f"<b>{len(issues):,}</b><br>Findings",
                x=0.5, y=0.5,
                font_size=22,
                showarrow=False
            )

            st.plotly_chart(chart, width="stretch")
        else:
            st.success("No selected findings.")


    a, b, c = st.columns(3)

    a.error(f"Errors: {errors:,}")
    b.warning(f"Warnings: {warnings:,}")
    c.info(f"Information: {information:,}")

    excluded = len(all_issues) - len(issues)

    if excluded:
        st.caption(
            f"{excluded:,} findings excluded by inspection settings."
        )


with findings:
    st.title("Inspection Findings")
    st.caption(
        "Search, filter and investigate building model issues."
    )

    if df.empty:
        st.success("No findings under the selected checks.")

    else:
        results = df.copy()

        search = st.text_input(
            "Search findings",
            placeholder="Search by name, ID, component or issue..."
        )

        col1, col2, col3 = st.columns(3)

        severity = col1.multiselect(
            "Severity",
            ["ERROR", "WARNING", "INFO"]
        )

        component = col2.multiselect(
            "Component type",
            sorted(df["type"].unique())
        )

        issue = col3.multiselect(
            "Issue description",
            sorted(df["message"].unique())
        )

        if severity:
            results = results[
                results["severity"].isin(severity)
            ]

        if component:
            results = results[
                results["type"].isin(component)
            ]

        if issue:
            results = results[
                results["message"].isin(issue)
            ]

        if search.strip():
            mask = results.astype(str).apply(
                lambda col: col.str.contains(
                    search.strip(),
                    case=False,
                    regex=False
                )
            ).any(axis=1)

            results = results[mask]

        st.write("")

        x, y, z, w = st.columns(4)

        x.metric("Matching findings", f"{len(results):,}")

        y.metric(
            "Errors",
            int((results["severity"] == "ERROR").sum())
        )

        z.metric(
            "Warnings",
            int((results["severity"] == "WARNING").sum())
        )

        w.metric(
            "Information",
            int((results["severity"] == "INFO").sum())
        )

        st.write("")


        if not results.empty:

            grouped = (
                results.groupby(["severity", "message"])
                .agg(
                    Components=("step_id", "nunique"),
                    Occurrences=("step_id", "size")
                )
                .reset_index()
                .rename(columns={
                    "severity": "Severity",
                    "message": "Finding"
                })
                .sort_values("Components", ascending=False)
            )

            with st.expander(
                f"Grouped findings ({len(grouped):,} patterns)",
                expanded=True
            ):
                st.caption(
                    "Repeated findings grouped by severity and description."
                )

                st.dataframe(
                    grouped,
                    width="stretch",
                    hide_index=True,
                    height=280
                )

        st.subheader("Individual Findings")

        display = results.rename(columns={
            "id": "Global ID",
            "step_id": "STEP ID",
            "type": "Component",
            "name": "Name",
            "severity": "Severity",
            "message": "Finding"
        })

        display = display[[
            "Severity",
            "Component",
            "Finding",
            "Name",
            "STEP ID",
            "Global ID"
        ]]

        st.caption(
            f"Showing {len(results):,} of {len(df):,} findings"
        )

        if display.empty:
            st.warning("No findings match your filters.")

        else:
            st.dataframe(
                display,
                width="stretch",
                hide_index=True,
                height=420
            )

            csv_data = display.replace(
                r"^([=+@-])", r"'\1", regex=True
            ).to_csv(index=False)

            st.download_button(
                "Download Filtered Results (CSV)",
                data=csv_data.encode("utf-8-sig"),
                file_name="ModelAudit_Findings.csv",
                mime="text/csv",
                on_click="ignore"
            )

from report import write_report

st.sidebar.divider()
st.sidebar.subheader("Export Results")

with TemporaryDirectory() as folder:

    report_path = Path(folder) / "ModelAudit.xlsx"

    write_report(report_path, name, model.schema, elements, issues,
        mode=mode, checks=(include_placeholders, include_empty, include_materials, include_spatial, include_names))

    excel_data = report_path.read_bytes()

st.sidebar.download_button(
    label="Download Audit Report",
    data=excel_data,
    file_name=f"{Path(name).stem}_Audit.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    type="primary",
    width="stretch",
    on_click="ignore"
)

st.sidebar.caption(
    "Includes all inspection findings, "
    "component inventory and summary statistics."
)



with compare_page:
    # Building revision comparison
    from compare import compare_models



    st.header("Revision Comparison")

    st.caption(
        "Compare an earlier building design against "
        "the currently selected model."
    )

    original_file = st.file_uploader(
        "Upload original building model",
        type=["ifc"],
        key="original_model"
    )

    if original_file is not None:

        try:

            with TemporaryDirectory() as folder:

                original_path = Path(folder) / "original.ifc"

                original_path.write_bytes(
                    original_file.getvalue()
                )

                original_model = ifcopenshell.open(
                    str(original_path)
                )

            changes = compare_models(
                original_model,
                model,
                categories
            )

        except Exception as error:

            st.error(f"Comparison failed: {error}")
            st.stop()

        left, right = st.columns(2)

        left.info(f"Original: {original_file.name}")
        right.info(f"Revised: {name}")

        change_df = pd.DataFrame(changes)

        change_counts = Counter(
            item["Change"] for item in changes
        )

        a, b, c, d = st.columns(4)

        a.metric(
            "Comparison findings",
            len(changes),
            border=True
        )

        b.metric(
            "New IDs",
            change_counts["New ID"],
            border=True
        )

        c.metric(
            "Missing IDs",
            change_counts["Missing ID"],
            border=True
        )

        d.metric(
            "Duplicate IDs",
            change_counts["Duplicate ID - review required"],
            border=True
        )

        if changes:


            st.subheader("Detected Changes")

            r = change_df.copy()

            r["Change"] = r["Change"].replace({
                "OverallWidth": "Width changed",
                "OverallHeight": "Height changed",
                "New ID": "New identifier",
                "Missing ID": "Missing identifier",
                "Duplicate ID - review required": "Duplicate identifier"
            })

            with st.expander("Change breakdown"):
                st.dataframe(r["Change"].value_counts())

            q = st.text_input(
                "Search comparison",
                placeholder="Search components, properties or IDs..."
            )

            c1, c2 = st.columns(2)

            t = c1.multiselect(
                "Component type",
                sorted(r["Component"].unique()),
                key="revision_types"
            )

            k = c2.multiselect(
                "Change type",
                sorted(r["Change"].unique()),
                key="revision_changes"
            )

            if t:
                r = r[r["Component"].isin(t)]

            if k:
                r = r[r["Change"].isin(k)]

            if q.strip():
                mask = r.astype(str).apply(
                    lambda c: c.str.contains(
                        q.strip(), case=False, regex=False
                    )
                ).any(axis=1)

                r = r[mask]

            st.caption(f"Showing {len(r)} of {len(change_df)} differences")

            if r.empty:
                st.info("No matching changes.")
            else:
                st.dataframe(r, width="stretch", hide_index=True)

            st.caption("Excel export includes all detected differences.")

            if change_counts["Duplicate ID - review required"]:

                st.warning(
                    "Duplicate identifiers detected. "
                    "Some components require manual review."
                )

        else:

            st.success(
                "No differences detected in the "
                "properties being compared."
            )

    else:

        st.info(
            "Upload an earlier IFC file to compare revisions."
        )


        # Interactive 3D building viewer




st.session_state.pop("assembled_view", None)

@st.fragment
def render_explorer():
    import time

    started = time.perf_counter()

    import re
    from viewer import build_view
    from inspector import inspect_component

    st.title("3D Explorer")
    st.caption("Explore building geometry and inspection findings.")

    show_3d = st.toggle("Enable 3D Viewer")

    view, panel = st.columns([2, 1], gap="medium")

    with panel:
        with st.container(border=True):
            highlight_slot = st.empty()
            selected = inspect_component(model, elements, issues)

            locate = False

            if selected is not None:
                locate = highlight_slot.toggle(
                    "Highlight selected component",
                    key="highlight_component"
                )

    with view:
        if not show_3d:
            st.info("Enable the 3D viewer to display the building.")

        else:
            st.markdown(
    """
    <div style="display:flex;gap:22px;
    flex-wrap:wrap;font-size:14px;
    padding:8px 0 14px 0;">
    <span style="color:#EF4444">&#9632; Errors</span>
    <span style="color:#FACC15">&#9632; Warnings</span>
    <span style="color:#6385AB">&#9632; Information</span>
    <span style="color:#00E68A">&#9632; Selected</span>
    <span style="color:#A5B4C5">&#9632; Other</span>
    </div>
    """,
    unsafe_allow_html=True
)

            with st.spinner("Preparing building geometry..."):
                cache = st.session_state
                
                if "assembled_view" not in cache:
                
                    figure, skipped = build_view(elements, issues)
                
                    if figure is not None:
                        original = [
                            (t.color, t.opacity, t.visible)
                            for t in figure.data
                        ]
                
                        cache["assembled_view"] = (
                            figure, skipped, original
                        )
                
                else:
                    figure, skipped, original = cache["assembled_view"]
                
                    for trace, values in zip(figure.data, original):
                        trace.color = values[0]
                        trace.opacity = values[1]
                        trace.visible = values[2]
                

            if figure is not None and len(figure.data):

                if locate and selected is not None:
                    matches = []

                    for trace in figure.data:
                        numbers = re.findall(
                            r"#\d+", str(trace.name or "")
                        )
                        matches.append(f"#{selected}" in numbers)

                    if any(matches):
                        for trace, match in zip(figure.data, matches):
                            if match:
                                trace.color = "#00E68A"
                                trace.opacity = 1.0
                                trace.visible = True
                            else:
                                trace.opacity = 0.08

                        st.success(f"Component #{selected} highlighted")

                    else:
                        st.warning("No matching geometry found.")

                figure.update_layout(
                    height=720,
                    margin=dict(l=0, r=0, t=60, b=0)
                )

                st.plotly_chart(
                    figure,
                    width="stretch",
                    key="unified_building_view",
                    config={
                        "scrollZoom": True,
                        "displaylogo": False
                    }
                )

                st.caption(
                    f"{len(figure.data):,} geometry traces rendered"
                )

            else:
                st.warning("No building geometry available.")


    elapsed = time.perf_counter() - started

    st.caption(
        f"Explorer processing time: {elapsed:.2f} seconds"
    )


with explorer:
    render_explorer()

with compare_page:
    # Revision comparison Excel export

    import io
    import xlsxwriter

    if original_file is not None:

        output = io.BytesIO()

        workbook = xlsxwriter.Workbook(
            output,
            {
                "in_memory": True,
                "strings_to_formulas": False,
                "strings_to_urls": False
            }
        )

        sheet = workbook.add_worksheet("Revision Comparison")

        title = workbook.add_format({
            "bold": True,
            "font_size": 16,
            "font_color": "white",
            "bg_color": "#17334B",
            "align": "center",
            "valign": "vcenter"
        })

        header = workbook.add_format({
            "bold": True,
            "font_color": "white",
            "bg_color": "#00776E"
        })

        sheet.merge_range(
            "A1:F1",
            "ModelAudit | Revision Comparison",
            title
        )

        sheet.set_row(0, 35)

        sheet.write("A3", "Original model")
        sheet.write("B3", original_file.name)

        sheet.write("A4", "Revised model")
        sheet.write("B4", name)

        sheet.write("A5", "Total differences")
        sheet.write("B5", len(changes))

        columns = [
            "Component",
            "Name",
            "Change",
            "Original",
            "Revised",
            "Global ID"
        ]

        sheet.write_row(6, 0, columns, header)

        for row, change in enumerate(changes, 7):

            values = [
                change[column]
                for column in columns
            ]

            sheet.write_row(row, 0, values)

        sheet.set_column("A:A", 25)
        sheet.set_column("B:B", 65)
        sheet.set_column("C:C", 35)
        sheet.set_column("D:E", 45)
        sheet.set_column("F:F", 30)

        sheet.freeze_panes(7, 0)

        if changes:
            sheet.autofilter(
                6, 0, 6 + len(changes), 5
            )

        workbook.close()

        st.download_button(
            "Download Comparison Report",
            data=output.getvalue(),
            file_name="Revision_Comparison.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            width="stretch",
            on_click="ignore"
        )

