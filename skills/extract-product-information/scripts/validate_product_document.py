#!/usr/bin/env python3
"""Structural validator for extract-product-information Markdown documents.

This script checks document shape. It does not inspect product images and
cannot confirm that extracted values are accurate.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ALLERGEN_STATUSES = {
    "Contains",
    "May contain",
    "Declared free from",
    "Not declared",
    "Unknown",
    "Conflicting information",
}

ALLERGEN_FIELDS = [
    "Cereals Containing Gluten",
    "Crustaceans",
    "Eggs",
    "Fish",
    "Peanuts",
    "Soybeans",
    "Milk",
    "Nuts",
    "Celery",
    "Mustard",
    "Sesame",
    "Sulphur Dioxide and Sulphites",
    "Lupin",
    "Molluscs",
]

FOOD_CORE_FIELDS = {
    "Product Identification": [
        "Product Name",
        "Brand",
        "Product Category",
        "Product Variant",
    ],
    "Product Identifiers": ["GTIN"],
    "Packaging Information": ["Units per Package"],
    "Quantity and Inventory": ["Net Quantity", "Base Unit"],
    "Ingredients": ["Original Ingredient Declaration"],
    "Allergens": ALLERGEN_FIELDS,
    "Storage and Handling": ["Storage Instructions", "Storage After Opening"],
    "Shelf Life and Traceability": [
        "Best Before Date",
        "Use By Date",
        "Batch Number",
    ],
    "Manufacturer and Supplier": ["Manufacturer Name"],
    "Origin and Provenance": ["Country of Origin"],
    "Extraction Metadata": ["Source Images", "Manual Review Required"],
}

NUTRITION_CORE_FIELDS = [
    "Nutrition Reference Quantity",
    "Energy kJ",
    "Energy kcal",
    "Fat",
    "Saturated Fat",
    "Carbohydrates",
    "Sugars",
    "Protein",
    "Salt",
]

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
FIELD_RE = re.compile(r"^- ([^:]+): (.+)$")
NUTRITION_HEADING_RE = re.compile(r"^Nutritional Information\b")


def parse_document(text: str) -> tuple[list[str], dict[str, dict[str, str]]]:
    errors: list[str] = []
    sections: dict[str, dict[str, str]] = {}
    h1_count = 0
    current_section: str | None = None
    seen_content = False

    if text.startswith("---\n") or text.startswith("---\r\n"):
        errors.append("YAML frontmatter is not allowed")

    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.rstrip("\n")
        stripped = line.strip()

        if stripped.startswith("```"):
            errors.append(f"Line {line_number}: code fences are not allowed")
            continue
        if stripped.startswith("|"):
            errors.append(f"Line {line_number}: Markdown tables are not allowed")
            continue
        if stripped.startswith("- [ ]") or stripped.startswith("- [x]") or stripped.startswith("- [X]"):
            errors.append(f"Line {line_number}: checkbox lists are not allowed")
            continue
        if stripped.startswith("<!--") or stripped.endswith("-->"):
            errors.append(f"Line {line_number}: HTML comments are not allowed in generated documents")
            continue

        heading = HEADING_RE.match(line)
        if heading:
            seen_content = True
            level = len(heading.group(1))
            title = heading.group(2)
            if level == 1:
                h1_count += 1
                current_section = None
            elif level == 2:
                current_section = title
                if current_section in sections:
                    errors.append(f"Line {line_number}: duplicate section '{current_section}'")
                sections.setdefault(current_section, {})
            elif level >= 3:
                if current_section is None:
                    errors.append(f"Line {line_number}: level-three heading outside a section")
            continue

        if not stripped:
            continue

        seen_content = True
        field = FIELD_RE.match(line)
        if field:
            if current_section is None:
                errors.append(f"Line {line_number}: field outside a level-two section")
                continue
            key = field.group(1).strip()
            value = field.group(2).strip()
            if not key or not value:
                errors.append(f"Line {line_number}: empty key or value")
                continue
            if key.startswith("**") or key.endswith("**"):
                errors.append(f"Line {line_number}: bold keys are not allowed")
            section_fields = sections.setdefault(current_section, {})
            if key in section_fields:
                errors.append(
                    f"Line {line_number}: duplicate key '{key}' in section '{current_section}'"
                )
            section_fields[key] = value
            continue

        if stripped.startswith("- "):
            errors.append(
                f"Line {line_number}: list item is not a '- Key: Value' field"
            )
        else:
            errors.append(f"Line {line_number}: unexpected content '{stripped}'")

    if not seen_content:
        errors.append("Document is empty")
    if h1_count != 1:
        errors.append(f"Expected exactly one level-one heading, found {h1_count}")

    for section_name, fields in sections.items():
        if not fields:
            errors.append(f"Section '{section_name}' has no fields")

    return errors, sections


def is_non_food(sections: dict[str, dict[str, str]]) -> bool:
    ingredients = sections.get("Ingredients", {})
    declaration = ingredients.get("Original Ingredient Declaration", "")
    category = sections.get("Product Identification", {}).get("Product Category", "")
    if declaration == "Not applicable":
        return True
    non_food_markers = ("cleaning", "supply", "supplies", "chemical", "disposable")
    return any(marker in category.lower() for marker in non_food_markers)


def validate_core_fields(sections: dict[str, dict[str, str]]) -> list[str]:
    errors: list[str] = []
    non_food = is_non_food(sections)

    for section_name, keys in FOOD_CORE_FIELDS.items():
        if non_food and section_name in {"Ingredients", "Allergens"}:
            continue
        fields = sections.get(section_name)
        if fields is None:
            errors.append(f"Missing required section '{section_name}'")
            continue
        for key in keys:
            if key not in fields:
                errors.append(f"Missing core field '{key}' in section '{section_name}'")

    nutrition_sections = [
        name for name in sections if NUTRITION_HEADING_RE.match(name)
    ]
    if non_food:
        return errors
    if not nutrition_sections:
        errors.append("Missing a Nutritional Information section")
        return errors

    for section_name in nutrition_sections:
        fields = sections[section_name]
        for key in NUTRITION_CORE_FIELDS:
            if key not in fields:
                errors.append(f"Missing core field '{key}' in section '{section_name}'")
    return errors


def validate_allergen_statuses(sections: dict[str, dict[str, str]]) -> list[str]:
    errors: list[str] = []
    fields = sections.get("Allergens")
    if not fields or is_non_food(sections):
        return errors
    for key in ALLERGEN_FIELDS:
        value = fields.get(key)
        if value is None:
            continue
        if value not in ALLERGEN_STATUSES:
            errors.append(
                f"Allergen field '{key}' has invalid status '{value}'"
            )
    return errors


def validate_metadata(sections: dict[str, dict[str, str]]) -> list[str]:
    errors: list[str] = []
    metadata = sections.get("Extraction Metadata", {})
    schema_version = metadata.get("Schema Version")
    if schema_version and schema_version != "1.0.0":
        errors.append(
            f"Unexpected Schema Version '{schema_version}', expected '1.0.0'"
        )
    for key in (
        "Product Identification Confidence",
        "Extraction Confidence",
    ):
        value = metadata.get(key)
        if value and value not in {"High", "Medium", "Low"}:
            errors.append(f"{key} must be High, Medium, or Low")
    review = metadata.get("Manual Review Required")
    if review and review not in {"Yes", "No"}:
        errors.append("Manual Review Required must be Yes or No")
    return errors


def validate_path(path: Path) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return [f"Cannot read {path}: {exc}"]
    except UnicodeDecodeError:
        return [f"{path} is not valid UTF-8"]

    errors, sections = parse_document(text)
    errors.extend(validate_core_fields(sections))
    errors.extend(validate_allergen_statuses(sections))
    errors.extend(validate_metadata(sections))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate extract-product-information Markdown documents."
    )
    parser.add_argument("documents", nargs="+", help="Product Markdown files")
    args = parser.parse_args()

    failed = False
    for document in args.documents:
        path = Path(document)
        errors = validate_path(path)
        if errors:
            failed = True
            print(f"{path}: FAIL")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"{path}: PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
