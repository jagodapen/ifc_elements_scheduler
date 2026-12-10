import ifcopenshell
import argparse
import csv
from pathlib import Path
import ifcopenshell.util.element as element_util
from collections import Counter

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Exports elements list from IFC to CSV and summarizes items count"
    )
    parser.add_argument("ifc_file", type=Path, help="Path to .ifc file")
    parser.add_argument("csv_file", type=Path, help="Path to .csv file")
    parser.add_argument(
        "-c",
        "--check",
        action="store_true",
        help="Lists invalid elements",
    )
    return parser.parse_args()


def get_elements_data(ifc_path: Path) -> tuple[list[dict], list[dict]]:
    model = ifcopenshell.open(str(ifc_path))
    element_groups = ["IfcWall", "IfcDoor", "IfcWindow", "IfcSlab"]
    rows: list[dict] = []
    issue_rows: list[dict] = []

    for group_name in element_groups:
        elements = model.by_type(group_name)

        for element in elements:
            el_type = element_util.get_type(element)
            row = {
                "GlobalId": element.GlobalId,
                "Class": element.is_a(),
                "Name": element.Name,
                "Type": el_type.Name if el_type else "",
                "Container": get_element_container(element),
                "IsExternal": get_element_common_pset(element, "IsExternal")
            }

            rows.append(row)

            validation_errors = validate_element(row)
            if validation_errors:
                issue_row = dict(row)
                issue_row["Validation error"] = "; ".join(validation_errors)
                issue_rows.append(issue_row)

            
    return rows, issue_rows

def validate_element(row: dict) -> list[str]:
    reasons: list[str] = []

    if row["IsExternal"] == None:
        reasons.append("missing IsExternal")
    if not row["Container"]:
        reasons.append("missing storey assignment")
    if not row["Type"]:
        reasons.append("missing Type")

    return reasons

def get_element_common_pset(element, pset_name: str) -> bool | None:
    psets = element_util.get_psets(element)
    common_pset = next(
        (props for name, props in psets.items() if name.startswith("Pset_") and name.endswith("Common")),
        {},
    )
    element_pset_value = common_pset.get(pset_name)

    return element_pset_value

def get_element_container(element) -> str:
    container = element_util.get_container(element)
    if container is None:
        return ""
    return container.Name or container.LongName or ""

def export_csv(csv_path: Path, data: list[dict], fieldnames: list[dict]) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    with csv_path.open(mode="w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)


if __name__ == "__main__":
    args = parse_args()
    all_data, issues_data = get_elements_data(args.ifc_file)
    fieldnames = ["GlobalId", "Class", "Name", "Type", "Container", "IsExternal"]
    export_csv(args.csv_file, all_data, fieldnames)
    for cls, n in Counter(r["Class"] for r in all_data).items():
                print(f"{cls}: {n}")

    if args.check:
        issues_path = args.csv_file.with_name(f"{args.csv_file.stem}_issues.csv")
        issues_fieldnames = fieldnames + ["Validation error"]
        export_csv(issues_path, issues_data, issues_fieldnames)
        for cls, n in Counter(r["Validation error"] for r in issues_data).items():
                    print(f"{cls}: {n}")