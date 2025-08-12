# type: ignore

import argparse
import ast
import csv
import os
import sys
from collections import defaultdict
from typing import NamedTuple, Optional


class ClassMetrics(NamedTuple):
    name: str
    a: float
    m: float
    sum_mu: float
    lcom5: Optional[float]
    cbo: int
    notes: str
    module_path: str


def is_dataclass(class_node: ast.ClassDef) -> bool:
    for dec in class_node.decorator_list:
        if (isinstance(dec, ast.Name) and dec.id == "dataclass") or (
            isinstance(dec, ast.Attribute) and dec.attr == "dataclass"
        ):
            return True
        if isinstance(dec, ast.Call):
            func = dec.func
            if (isinstance(func, ast.Name) and func.id == "dataclass") or (
                isinstance(func, ast.Attribute) and func.attr == "dataclass"
            ):
                return True
    return False


def is_class_method(func: ast.FunctionDef) -> bool:
    return any(
        (isinstance(d, ast.Name) and d.id in {"classmethod", "staticmethod"})
        or (isinstance(d, ast.Attribute) and d.attr in {"classmethod", "staticmethod"})
        for d in func.decorator_list
    )


def is_property(func: ast.FunctionDef) -> bool:
    return any(
        (isinstance(d, ast.Name) and d.id == "property")
        or (isinstance(d, ast.Attribute) and d.attr == "property")
        for d in func.decorator_list
    )


def extract_metrics(
    tree: ast.Module,
    all_classes: set[str],
    dataclass_classes,
    enum_classes,
    filename: str,
) -> list["ClassMetrics"]:
    class_defs = [node for node in tree.body if isinstance(node, ast.ClassDef)]
    results = []

    for class_node in class_defs:
        class_name = class_node.name

        # Skip nested classes
        if any(isinstance(p, ast.ClassDef) for p in ast.iter_child_nodes(class_node)):
            continue

        is_dc = is_dataclass(class_node)
        methods = [
            n
            for n in class_node.body
            if isinstance(n, ast.FunctionDef)
            and not n.name.startswith("_")
            and not is_class_method(n)
            and not is_property(n)
        ]

        # Collect instance attributes (currently only those assigned in __init__)
        instance_attrs = set()
        if not is_dc:
            for node in class_node.body:
                if isinstance(node, ast.FunctionDef) and node.name == "__init__":
                    for stmt in ast.walk(node):
                        if (
                            isinstance(stmt, ast.Attribute)
                            and isinstance(stmt.ctx, ast.Store)
                            and isinstance(stmt.value, ast.Name)
                            and stmt.value.id == "self"
                        ):
                            instance_attrs.add(stmt.attr)

        a = float(len(instance_attrs))
        m = float(len(methods))

        # For each method, count how many distinct instance attrs it uses
        method_attr_use: list[int] = []
        for method in methods:
            used_attrs = {
                stmt.attr
                for stmt in ast.walk(method)
                if isinstance(stmt, ast.Attribute)
                and isinstance(stmt.value, ast.Name)
                and stmt.value.id == "self"
                and stmt.attr in instance_attrs
            }
            method_attr_use.append(len(used_attrs))

        sum_mu = float(sum(method_attr_use))

        if a == 0 or m <= 1:
            lcom5 = 0.0
        else:
            lcom5 = (m - (sum_mu / a)) / (m - 1)
        lcom5 = round(max(lcom5, 0.0), 6)

        # CBO analysis
        class_cbo: set[str] = set()
        for node in ast.walk(class_node):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                if (
                    node.func.id in all_classes
                    and node.func.id != class_name
                    and node.func.id not in dataclass_classes
                    and node.func.id not in enum_classes
                ):
                    class_cbo.add(node.func.id)

            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if (
                    isinstance(node.func.value, ast.Name)
                    and node.func.value.id in all_classes
                    and node.func.value.id != class_name
                    and node.func.value.id not in dataclass_classes
                    and node.func.value.id not in enum_classes
                ):
                    class_cbo.add(node.func.value.id)

            elif isinstance(node, ast.Name):
                if (
                    node.id in all_classes
                    and node.id != class_name
                    and node.id not in dataclass_classes
                    and node.id not in enum_classes
                ):
                    class_cbo.add(node.id)

            elif isinstance(node, ast.Attribute) and (
                isinstance(node.value, ast.Name)
                and node.value.id in all_classes
                and node.value.id != class_name
                and node.value.id not in dataclass_classes
                and node.value.id not in enum_classes
            ):
                class_cbo.add(node.value.id)

        cbo = len(class_cbo) if not is_dc and class_name not in enum_classes else 0
        print(class_name, cbo)

        notes = ""
        if is_dc:
            notes = "Dataclass (excluded from metrics)"
        elif class_name in enum_classes:
            notes = "Enum (excluded from metrics)"

        results.append(
            ClassMetrics(
                name=class_name,
                a=a,
                m=m,
                sum_mu=sum_mu,
                lcom5=None if is_dc else lcom5,
                cbo=cbo,
                notes=notes,
                module_path=filename,
            )
        )

    return results


def parse_python_file(filepath: str) -> Optional[ast.Module]:
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return ast.parse(f.read(), filename=filepath)
    except (SyntaxError, UnicodeDecodeError):
        print(f"Skipping invalid file: {filepath}", file=sys.stderr)
        return None


def find_py_files(base_dir: str) -> list[str]:
    py_files = []
    for root, _, files in os.walk(base_dir):
        for file in files:
            if file.endswith(".py"):
                py_files.append(os.path.join(root, file))
    return py_files


def write_csv(results: list[ClassMetrics], out_file: Optional[str]) -> None:
    headers = ["Class", "a", "m", "sum_mu", "LCOM5", "CBO", "Notes"]
    rows = []
    for r in results:
        rows.append(
            [
                r.name,
                r.a,
                r.m,
                r.sum_mu,
                "" if r.lcom5 is None else r.lcom5,
                r.cbo,
                r.notes,
            ]
        )

    print("\nCSV Output:\n")
    writer = csv.writer(sys.stdout)
    writer.writerow(headers)
    writer.writerows(rows)

    if out_file:
        with open(out_file, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(rows)


def compute_summary(results: list[ClassMetrics], base_dir: str) -> str:
    def average(vals: list[int | float]) -> float:
        return round(sum(vals) / len(vals), 4) if vals else 0.0

    overall_a = average([r.a for r in results if not r.notes])
    overall_m = average([r.m for r in results if not r.notes])
    overall_mu = average([r.sum_mu for r in results if not r.notes])
    overall_lcom5 = average([r.lcom5 for r in results if r.lcom5 is not None])
    overall_cbo = average([r.cbo for r in results if not r.notes])

    summary = [f"\nSummary for {base_dir}:"]
    summary.append(f"  Avg a      : {overall_a}")
    summary.append(f"  Avg m      : {overall_m}")
    summary.append(f"  Avg sum_mu : {overall_mu}")
    summary.append(f"  Avg LCOM5  : {overall_lcom5}")
    summary.append(f"  Avg CBO    : {overall_cbo}")

    subdirs: dict[str, list[ClassMetrics]] = defaultdict(list)
    for r in results:
        rel = os.path.relpath(os.path.dirname(r.module_path), base_dir)
        subdirs[rel].append(r)

    summary.append("\nPer Subdirectory:")
    for subdir, group in subdirs.items():
        summary.append(f"  - {subdir}/:")
        summary.append(f"      Avg a     : {average([r.a for r in group])}")
        summary.append(f"      Avg m     : {average([r.m for r in group])}")
        summary.append(
            f"      Avg LCOM5 : {average([r.lcom5 for r in group if r.lcom5 is not None])}"
        )
        summary.append(f"      Avg CBO   : {average([r.cbo for r in group])}")

    return "\n".join(summary)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compute CBO and LCOM5 metrics per class in a Python package.",
    )
    parser.add_argument("directory", help="Root directory of Python package")
    parser.add_argument("--csv", help="Optional path to save CSV file")
    parser.add_argument("--summary", help="Optional path to save summary")
    args = parser.parse_args()

    base_dir = args.directory
    py_files = find_py_files(base_dir)
    results: list[ClassMetrics] = []

    # Collect all class names and identify dataclasses
    all_classes = set()
    dataclass_classes = set()
    enum_classes = set()
    file_asts: dict[str, ast.Module] = {}

    for f in py_files:
        tree = parse_python_file(f)
        if not tree:
            continue
        file_asts[f] = tree
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                # Add all non-nested classes to all_classes
                if not any(
                    isinstance(p, ast.ClassDef) for p in ast.iter_child_nodes(node)
                ):
                    all_classes.add(node.name)

                # Detect @dataclass decorator
                for deco in node.decorator_list:
                    if (isinstance(deco, ast.Name) and deco.id == "dataclass") or (
                        isinstance(deco, ast.Attribute) and deco.attr == "dataclass"
                    ):
                        dataclass_classes.add(node.name)
                    elif isinstance(deco, ast.Call):
                        func = deco.func
                        if (isinstance(func, ast.Name) and func.id == "dataclass") or (
                            isinstance(func, ast.Attribute) and func.attr == "dataclass"
                        ):
                            dataclass_classes.add(node.name)

                # Detect Enum classes
                for base in node.bases:
                    if (isinstance(base, ast.Name) and base.id == "Enum") or (
                        isinstance(base, ast.Attribute) and base.attr == "Enum"
                    ):
                        enum_classes.add(node.name)

    # Extract metrics
    for f, tree in file_asts.items():
        results.extend(
            extract_metrics(tree, all_classes, dataclass_classes, enum_classes, f),
        )

    write_csv(results, args.csv)

    # Compute and print summary
    summary = compute_summary(results, base_dir)
    print(summary)
    if args.summary:
        with open(args.summary, "w") as f:
            f.write(summary)


if __name__ == "__main__":
    main()
