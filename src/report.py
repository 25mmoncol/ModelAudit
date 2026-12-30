import xlsxwriter
from collections import Counter


def write_report(path, model_name, schema, elements, issues, mode="Unspecified", checks=None):

    path.parent.mkdir(parents=True, exist_ok=True)

    workbook = xlsxwriter.Workbook(str(path), {
        "strings_to_formulas": False,
        "strings_to_urls": False
    })

    summary = workbook.add_worksheet("Summary")
    findings = workbook.add_worksheet("Findings")
    patterns = workbook.add_worksheet("Patterns")
    components = workbook.add_worksheet("Components")

    # Formatting
    title = workbook.add_format({
        "bold": True,
        "font_size": 18,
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

    error = workbook.add_format({
        "bg_color": "#FFCCCC",
        "font_color": "#990000"
    })

    warning = workbook.add_format({
        "bg_color": "#FFF2CC",
        "font_color": "#996600"
    })

    info = workbook.add_format({
        "bg_color": "#DDEBF7",
        "font_color": "#17365D"
    })

    colors = {
        "ERROR": error,
        "WARNING": warning,
        "INFO": info
    }

    # Calculate statistics
    counts = Counter(i["severity"] for i in issues)
    messages = Counter()
    ids = {}

    for item in issues:
        key = (item["severity"], item["message"])
        messages[key] += 1
        ids.setdefault(key, set()).add(item["step_id"])
    affected = Counter(i["step_id"] for i in issues)

    # Summary worksheet
    summary.set_column("A:A", 30)
    summary.set_column("B:B", 36)
    summary.set_column("C:F", 18)
    from datetime import datetime
    summary.write_row("A12", ["Inspection mode", mode])
    summary.write_row("A13", [
        "Generated",
        datetime.now().astimezone().isoformat(timespec="minutes")
    ])
    wrap = workbook.add_format({
        "text_wrap": True,
        "valign": "vcenter"
    })
    if checks is not None:
        labels = [
            "Placeholder values",
            "Empty properties",
            "Missing materials",
            "Missing spatial assignments",
            "Missing component names"
        ]
        start = 15 + len(set(e.is_a() for e in elements))
        summary.write_row(start, 0, ["Optional checks", "Included"], header)
        for i, (label, enabled) in enumerate(zip(labels, checks), start + 1):
            summary.write_row(i, 0, [label, "Yes" if enabled else "No"])
    summary.set_row(0, 36)
    summary.hide_gridlines(2)

    summary.merge_range(
        "A1:F1",
        "ModelAudit | BIM Quality Report",
        title
    )

    summary.write_row("A3", ["Metric", "Value"], header)

    data = [
        ["Model", model_name],
        ["IFC Version", schema],
        ["Elements inspected", len(elements)],
        ["Affected elements", len(affected)],
        ["Total findings", len(issues)],
        ["Errors", counts["ERROR"]],
        ["Warnings", counts["WARNING"]],
        ["Information", counts["INFO"]]
    ]

    for row, values in enumerate(data, 3):
        summary.write_row(row, 0, values)

    # Component breakdown
    types = Counter(e.is_a() for e in elements)

    summary.write_row(
        "A14",
        ["Component type", "Quantity"],
        header
    )

    for row, (name, count) in enumerate(types.items(), 14):
        summary.write_row(row, 0, [name, count])

    # Chart
    if types:
        chart = workbook.add_chart({"type": "bar"})

        chart.add_series({
            "name": "Components",
            "categories": ["Summary", 14, 0, 13 + len(types), 0],
            "values": ["Summary", 14, 1, 13 + len(types), 1],
            "fill": {"color": "#00776E"}
        })

        chart.set_title({"name": "Building Components"})
        chart.set_legend({"none": True})

        summary.insert_chart("D3", chart)

    # Findings worksheet
    findings.write_row(0, 0, [
        "Severity", "STEP ID", "Component",
        "Name", "Finding", "Global ID"
    ], header)

    findings.set_column("A:B", 16)
    findings.set_column("C:C", 28)
    findings.set_column("D:D", 52, wrap)
    findings.set_column("E:E", 58, wrap)
    findings.set_column("F:F", 32)

    for row, issue in enumerate(issues, 1):

        findings.write(
            row, 0,
            issue["severity"],
            colors[issue["severity"]]
        )

        findings.write_row(row, 1, [
            issue["step_id"],
            issue["type"],
            issue["name"],
            issue["message"],
            issue["id"]
        ])

    findings.freeze_panes(1, 1)

    if issues:
        findings.autofilter(0, 0, len(issues), 5)

    # Patterns worksheet

    patterns.write_row(0, 0, [
        "Severity", "Finding",
        "Components", "Occurrences"
    ], header)

    patterns.set_column("A:A", 16)
    patterns.set_column("B:B", 72, wrap)
    patterns.set_column("C:D", 20)

    order = sorted(
        messages,
        key=lambda k: (-len(ids[k]), -messages[k], k)
    )

    for row, key in enumerate(order, 1):
        level, message = key

        patterns.write(row, 0, level, colors[level])

        patterns.write_row(row, 1, [
            message,
            len(ids[key]),
            messages[key]
        ])

    patterns.freeze_panes(1, 1)

    if messages:
        patterns.autofilter(0, 0, len(messages), 3)

    # Components worksheet
    components.write_row(0, 0, [
        "STEP ID", "Type", "Name",
        "Global ID", "Findings"
    ], header)

    components.set_column("A:A", 15)
    components.set_column("B:B", 28)
    components.set_column("C:C", 60, wrap)
    components.set_column("D:D", 32)
    components.set_column("E:E", 15)

    for row, element in enumerate(elements, 1):

        components.write_row(row, 0, [
            element.id(),
            element.is_a(),
            element.Name or "Unnamed",
            element.GlobalId,
            affected[element.id()]
        ])

    components.freeze_panes(1, 0)

    if elements:
        components.autofilter(0, 0, len(elements), 4)

    if elements:
        components.conditional_format(
            1, 0, len(elements), 4,
            {
                "type": "formula",
                "criteria": "=$E2>0",
                "format": info
            }
        )

    for sheet in (summary, findings, patterns, components):

        sheet.set_landscape()
        sheet.set_paper(1)
        sheet.fit_to_pages(1, 0)

        sheet.set_footer(
            "&LModelAudit&RPage &P of &N"
        )

        if sheet != summary:
            sheet.repeat_rows(0)

    workbook.close()

    print(f"Excel report saved to {path}")