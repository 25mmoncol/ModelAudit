# ModelAudit

**Automated BIM quality assurance and building model revision analysis.**

ModelAudit is a Python-based engineering application that
inspects Industry Foundation Classes (IFC) building models,
identifies data quality issues, visualizes building geometry
and compares design revisions.

The application helps users investigate model inconsistencies
before downstream coordination, analysis and reporting.

![ModelAudit 3D Explorer highlighting a component with an invalid width](docs/screenshots/explorer.png)

## Key Features

- Automated component-level quality inspections
- Interactive inspection dashboard
- Searchable and filterable findings
- Repeated issue detection and grouping
- Interactive 3D building visualization
- Individual component inspection and highlighting
- IFC model revision comparison
- Configurable inspection presets
- Excel and CSV reporting

## Application Screenshots

### Inspection Overview

Interactive building inventory, inspection statistics and severity distribution.

![Inspection Overview](docs/screenshots/overview.png)

### Inspection Findings

Search, filter and investigate individual and recurring quality issues.

![Inspection Findings](docs/screenshots/findings.png)

### Revision Comparison

Compare building revisions and identify changed properties and identifiers.

![Revision Comparison](docs/screenshots/comparison.png)

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application and inspection logic |
| IfcOpenShell | IFC parsing and geometry extraction |
| Streamlit | Interactive web application |
| Plotly | 3D visualization and analytics |
| Pandas | Data processing and filtering |
| XlsxWriter | Excel report generation |
| unittest | Automated testing |

## Supported Model Formats

Tested with IFC2X3 and IFC4 building models.


## Installation

Developed and tested using Python 3.14.7 on Windows.

Download or clone this repository and open a terminal
in the project directory.

### 1. Create a virtual environment

```powershell
python -m venv .venv
```

### 2. Activate the environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Launch ModelAudit

```powershell
python -m streamlit run src/app.py
```

The application should open in your default browser.

## Quick Demonstration

Two sample IFC models are included in the repository.

| Model | Description |
|---|---|
| duplex.ifc | Original reference building |
| test_building.ifc | Modified building containing intentional defects |

### Inspect a building

1. Launch ModelAudit.
2. Upload `models/test_building.ifc`.
3. Select Standard inspection mode.
4. Review the Overview and Findings tabs.
5. Enable the 3D Explorer.
6. Select and highlight an affected component.
7. Download the Excel audit report.

### Compare building revisions

1. Keep `test_building.ifc` as the current model.
2. Open the Compare tab.
3. Upload `duplex.ifc` as the original model.
4. Review the six detected comparison findings.
5. Download the revision comparison report.


## Inspection Engine

ModelAudit performs component-level inspections across
eight supported IFC categories.

| Component | IFC Class |
|---|---|
| Walls | IfcWall |
| Doors | IfcDoor |
| Windows | IfcWindow |
| Spaces | IfcSpace |
| Building storeys | IfcBuildingStorey |
| Stairs | IfcStair |
| Roofs | IfcRoof |
| Slabs | IfcSlab |

### Automated Quality Checks

- Missing and duplicate global identifiers
- Missing component names
- Invalid or missing door and window dimensions
- Missing spatial assignments
- Missing material assignments
- Empty property values
- Potential placeholder values

### Inspection Modes

| Mode | Description |
|---|---|
| Standard | Essential component quality checks |
| Detailed | All available inspection checks |
| Custom | User-configurable optional checks |

## Testing and Validation

Nine automated tests cover component counts,
identifier integrity, dimensional validation,
missing attributes and revision comparison.

Run the test suite using:

```powershell
python src/test_audit.py
```

### Demonstration Model Results

Using test_building.ifc in Standard mode:

| Metric | Result |
|---|---:|
| Components inspected | 144 |
| Affected components | 6 |
| Errors | 4 |
| Warnings | 2 |
| Issue patterns | 4 |
| Revision comparison findings | 6 |

### Larger Model Testing

ModelAudit was also tested against a 12.4 MB
architectural clinic model.

| Metric | Observed result |
|---|---:|
| Components inspected | 1,671 |
| Informational findings | 50,020 |
| Grouped issue patterns | 47 |
| Geometry traces rendered | 1,419 |
| Initial 3D processing | 61.5 seconds |
| Subsequent component selection | 4-5 seconds |

Performance measurements are specific to the development
environment and vary with hardware and model complexity.


## Software Architecture

ModelAudit separates inspection logic, visualization,
revision comparison and reporting into dedicated modules.

| Module | Responsibility |
|---|---|
| app.py | Application interface and workflow |
| audit.py | Component inspection engine |
| compare.py | Model revision comparison |
| viewer.py | Geometry extraction and 3D rendering |
| inspector.py | Individual component investigation |
| report.py | Excel report generation |
| create_test.py | Controlled defect generation |
| test_audit.py | Automated test suite |
| main.py | Command-line workflow |

## Current Limitations

- Inspection coverage is limited to supported IFC categories.
- Placeholder detection uses rule-based heuristics.
- Complex geometry can increase initial rendering time.
- Revision comparison covers selected component properties.
- Duplicate identifiers may require manual investigation.

ModelAudit is a data quality assurance tool.
It does not certify building code compliance,
structural safety or full IFC schema conformity.

## Future Development

- Expanded IFC component coverage
- Configurable dimensional validation rules
- BuildingSMART IDS specification support
- Geometry change detection between revisions
- Additional automated regression tests
- Improved large-model rendering performance

## Sample Model Attribution

The included demonstration models are based on the
buildingSMART Duplex Apartment dataset, distributed
under Creative Commons Attribution 4.0.

See [Model Attribution](models/ATTRIBUTION.md)
for original sources, licensing and modifications.



