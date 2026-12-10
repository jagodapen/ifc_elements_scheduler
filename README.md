# IFC Elements Scheduler

Pre-sharing data quality check for IFC models: schedules key elements and flags missing type, storey and IsExternal before information goes to Shared state (ISO 19650 Completeness)

## What does this script do?

The script analyzes a given IFC model, extracts selected building element groups (`IfcWall`, `IfcDoor`, `IfcWindow`, `IfcSlab`), reads their basic properties and spatial storey assignment, and exports the schedule to a **CSV** file.

Additionally, the script allows you to run a basic model validation and generate a separate report listing elements with missing data (missing type, missing storey assignment, or missing `IsExternal` property).

## Requirements and Installation

* Python 3.10+
* `ifcopenshell` library

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install ifcopenshell
```

## Usage

```bash
python elements_scheduler.py <ifc_file> <csv_file> [-c]
```

### Arguments

| Argument | Required? | Description |
| :--- | :--- | :--- |
| `ifc_file` | **Yes** | Path to the input `.ifc` model file. |
| `csv_file` | **Yes** | Path to the output `.csv` file. |
| `-c`, `--check` | No | Optional flag that runs element validation and saves an additional report with errors. |

### Usage Examples

Basic export of all selected elements to CSV:

```bash
python elements_scheduler.py model/building.ifc output/schedule.csv
```

Export with an additional report of elements with missing data:

```bash
python elements_scheduler.py model/building.ifc output/schedule.csv --check
```

## What does the script output?

1. **Main CSV file** (saved at the `csv_file` path) containing a list of elements with the following columns:
   * `GlobalId` – unique identifier of the element in the IFC model
   * `Class` – IFC class of the element (e.g., `IfcWall`, `IfcDoor`)
   * `Name` – element name
   * `Type` – object type name (`IfcTypeObject`)
   * `Container` – name of the building storey the element is assigned to
   * `IsExternal` – value of the `IsExternal` property from the `Pset_*Common` property set

2. **Validation errors CSV file** *(only with the `-c` / `--check` flag)* – saved in the same directory as the main file with `_issues` appended to the filename (e.g., `schedule_issues.csv`). It contains the same columns plus an additional `Validation error` column describing the detected missing data.

3. **Terminal summary** – prints the count of exported elements grouped by IFC class.

## Tests

Results verified based on the sample file: https://github.com/viktor-platform/ifc-sample-models/blob/main/sample-models/SampleBuilding.ifc