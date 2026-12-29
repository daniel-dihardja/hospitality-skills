# Extract product information

Extract restaurant product information from product images and write one structured Markdown document per distinct product and packaging variant.

## Overview

Kitchens, purchasing, and inventory work need reliable product facts from packaging: identity, quantity, ingredients, allergens, nutrition, storage, dates, and supplier details. This skill inspects the images you provide, groups views of the same product, and writes a parseable Markdown file next to those images.

The schema is a minimum. Extra facts on the pack are kept even when no predefined field exists. Missing label information is recorded with a standard status. The skill does not invent product facts.

## When to use

- You have photos of food packaging, ingredient labels, nutrition tables, barcodes, or supplier labels.
- You need product master data for inventory, recipes, costing, purchasing, allergens, or nutrition.
- You want one Markdown file per product, saved beside the source images.

## Quick start

From the folder that contains the product photos:

```text
/extract-product-information
```

Or name a directory or files:

```text
/extract-product-information inventory/passata
```

The skill inspects the images, writes one Markdown document per product, and reports counts, paths, review flags, and missing critical information.

## Inputs

| Input | Required | Description |
| --- | --- | --- |
| Directory or image files | No | If omitted, the current working directory is used. Subdirectories are ignored unless you ask to include them. |
| Readable product images | Yes | JPG, JPEG, PNG, WEBP, HEIC, HEIF, TIFF, BMP, or AVIF. |
| Extra facts | No | Prices, supplier names, or corrections you state yourself. |
| Allergen jurisdiction | No | Defaults to the EU 14 categories. |

If no usable images exist, the skill asks for images and writes nothing.

## Output

Each product becomes a Markdown file named:

`<brand>-<product-name>-<variant>-<net-quantity>.md`

The file uses one `#` heading, `##` sections, and `- Key: Value` lines. Calculated values and suggested inventory settings stay in separate sections.

See [examples/example-product.md](examples/example-product.md) for a complete fictional document. That example is demonstration data, not a real product record.

## Files

| File | Purpose |
| --- | --- |
| [SKILL.md](SKILL.md) | Execution workflow |
| [references/extraction-schema.md](references/extraction-schema.md) | Field definitions |
| [references/extraction-rules.md](references/extraction-rules.md) | Missing values, filenames, normalization, validation |
| [references/allergen-reference.md](references/allergen-reference.md) | Allergen statuses and review rules |
| [templates/product-template.md](templates/product-template.md) | Core document shape |
| [examples/example-product.md](examples/example-product.md) | Fictional complete example |
| [scripts/validate_product_document.py](scripts/validate_product_document.py) | Optional structural check |

## Optional validation

```bash
python3 scripts/validate_product_document.py path/to/product.md
```

The script checks Markdown structure. It does not read images.

## Limitations

- Extraction quality depends on image readability and label coverage.
- HEIC, HEIF, or AVIF files can be used only when the agent can open them.
- An extracted allergen profile is not a food-safety guarantee.
- The skill does not look up products online unless you explicitly ask for external research.
