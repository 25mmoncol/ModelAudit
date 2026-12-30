import ifcopenshell.geom as geom
import plotly.graph_objects as go
import streamlit as st

from hashlib import sha256


def build_view(elements, issues):

    model = elements[0].file

    key = sha256(
        model.to_string().encode()
    ).hexdigest()

    parts = {
        x.id(): x for x in elements
        if x.is_a("IfcElement")
    }

    parents = parts.copy()

    # Handle roofs and stairs
    for x in elements:

        if x.is_a("IfcStair") or x.is_a("IfcRoof"):

            for group in x.IsDecomposedBy:

                for part in group.RelatedObjects:

                    parts.pop(x.id(), None)

                    parts[part.id()] = part
                    parents[part.id()] = x

    # Retrieve previously generated geometry
    cached, meshes = st.session_state.get(
        "view3d", (None, {})
    )

    # Only rebuild when the model changes
    if cached != key:

        meshes = {}

        settings = geom.settings()

        settings.set(
            settings.USE_WORLD_COORDS,
            True
        )

        if parts:

            shapes = geom.iterator(
                settings,
                model,
                4,
                include=list(parts.values())
            )

            for shape in shapes:

                v = shape.geometry.verts
                f = shape.geometry.faces

                if v and f:

                    meshes[shape.id] = (v, f)

        st.session_state["view3d"] = (
            key,
            meshes
        )

    # Inspection colors
    colors = {
        "ERROR": "#ef4444",
        "WARNING": "#facc15",
        "INFO": "#6385AB"
    }

    flags = {}

    for row in issues:

        flags.setdefault(
            row["step_id"], set()
        ).add(row["severity"])

    # Generate the interactive building
    fig = go.Figure()

    for n, obj in parts.items():

        if n not in meshes:
            continue

        p = parents[n]

        v, f = meshes[n]

        levels = (
            flags.get(n, set()) |
            flags.get(p.id(), set())
        )

        level = next(
            (s for s in colors if s in levels),
            "Clear"
        )

        fig.add_mesh3d(

            x=v[::3],
            y=v[1::3],
            z=v[2::3],

            i=f[::3],
            j=f[1::3],
            k=f[2::3],

            color=colors.get(
                level, "#a5b4c5"
            ),

            name=f"{p.is_a()} #{p.id()} / part #{n}",

            text=f"{obj.Name or 'Unnamed'} | {level}",

            hoverinfo="name+text",

            flatshading=True,

            showlegend=False
        )

    fig.update_layout(

        height=540,

        uirevision=key,

        margin=dict(
            l=0, r=0, t=0, b=0
        ),

        scene=dict(
            aspectmode="data",
            xaxis_visible=False,
            yaxis_visible=False,
            zaxis_visible=False
        )
    )

    skipped = list(parts.keys() - meshes.keys())

    # Interactive 3D viewing controls

    normal = []
    xray = []
    issues_only = []
    hide_roof = []
    hide_walls = []

    for trace in fig.data:

        component = trace.name or ""

        has_issue = trace.color != "#a5b4c5"

        normal.append(True)

        xray.append(
            1.0 if has_issue else 0.12
        )

        issues_only.append(has_issue)

        hide_roof.append(
            not component.startswith("IfcRoof")
        )

        hide_walls.append(
            not component.startswith("IfcWall")
        )

    solid = [1.0] * len(fig.data)

    fig.update_layout(

        height=650,

        margin=dict(
            l=0, r=0, t=70, b=0
        ),

        updatemenus=[dict(

            type="buttons", showactive=False,
            direction="right",

            x=0,
            y=1.1,

            xanchor="left",
            yanchor="top",

            bgcolor="#1E293B",
            bordercolor="#475569",

            font=dict(
                color="#F1F5F9",
                size=13
            ),

            buttons=[

                dict(
                    label="Normal",
                    method="restyle",
                    args=[{
                        "visible": normal,
                        "opacity": solid
                    }]
                ),

                dict(
                    label="X-Ray",
                    method="restyle",
                    args=[{
                        "visible": normal,
                        "opacity": xray
                    }]
                ),

                dict(
                    label="Issues Only",
                    method="restyle",
                    args=[{
                        "visible": issues_only,
                        "opacity": solid
                    }]
                ),

                dict(
                    label="Hide Roof",
                    method="restyle",
                    args=[{
                        "visible": hide_roof,
                        "opacity": solid
                    }]
                ),

                dict(
                    label="Hide Walls",
                    method="restyle",
                    args=[{
                        "visible": hide_walls,
                        "opacity": solid
                    }]
                )
            ]
        )]
    )

    return fig, skipped