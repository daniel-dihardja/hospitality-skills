# Extract product information

Extract restaurant product information from product images and write one structured Markdown document per distinct product and packaging variant.

## Overview

Kitchens, purchasing, and inventory work need reliable product facts from packaging: identity, quantity, ingredients, allergens, nutrition, storage, dates, and supplier details. This skill inspects the images you provide, groups views of the same product, and writes a parseable Markdown file next to those images.

The schema is a minimum. Extra facts on the pack are kept even when no predefined field exists. Missing label information is recorded with a standard status. Accuracy comes before completeness: the skill captures every visible, relevant fact and leaves unknown values marked as missing.

## When to use

- You have photos of food packaging, ingredient labels, nutrition tables, barcodes, or supplier labels.
- You need product master data for inventory, recipes, costing, purchasing, allergens, or nutrition.
- You want one Markdown file per product and packaging variant, saved beside the source images.
- You want to refresh an existing product document after new photos are available.

## Quick start

From the hospitality working folder that contains the product photos, use `/extract-product-information` to process the images in the current directory.

`/extract-product-information`

The skill inspects the images, writes one Markdown document per product, and reports counts, paths, review flags, and missing critical information.

You can also name a directory or files:

Use `/extract-product-information` to process product photos in inventory/passata.

The examples in this README are illustrative. They are not records of a real run.

## Inputs

You can start with a directory, one or more image files, or a request to process product images with no path. The skill reuses information already given in the request.

| Input | Required | Description | Example |
|---|---|---|---|
| Directory | No | Folder that contains product images. If omitted, and no image files are named, the current working directory is used. | `inventory/passata` |
| Image files | No | One or more product photos to process. | `front.jpg` and `back.jpg` |
| Readable product images | Yes | Photos the agent can open. Supported extensions, matched case-insensitively: `.jpg`, `.jpeg`, `.png`, `.webp`, `.heic`, `.heif`, `.tif`, `.tiff`, `.bmp`, `.avif`. | A front label, back ingredient panel, and lid date photo |
| Search subdirectories | No | Recurse into subfolders only when you explicitly ask. | `Search subdirectories.` |
| Allergen jurisdiction | No | Defaults to the EU 14 allergen categories. Name another jurisdiction to add its required categories. | `Also check US major allergens.` |
| Extra facts | No | Prices, supplier names, corrections, or other facts you state yourself. Latest explicit corrections take priority. | `Supplier is Harbor Wholesale. Purchase price is 2.40 EUR.` |
| External research | No | Web lookup, product APIs, or supplier contact happens only when you explicitly ask. Extra findings stay separate and name their source. | `You may look up this product online.` |

If you name neither a directory nor image files, the skill uses the current working directory. It searches only that named directory or the current working directory. Generated product Markdown files are ignored while collecting images and used later when deciding whether to update an existing document.

PDF files, screenshots of unrelated screens, and Markdown files are not treated as product images.

If no usable images exist, the skill asks for images or a directory that contains them and writes nothing. If some images cannot be opened, it explains the format or open failure, asks for a supported readable format, and continues with any remaining readable images. Incomplete labels do not block document generation. Missing facts are recorded with a missing-value status.

A path that uses `..` to leave the named directory or the current working directory, or a symbolic link that resolves outside that root, is rejected. Recovery steps for a rejected path are unspecified.

## How it works

1. Resolve the image set from the named directory, the named image files, or the current working directory.
2. Stop if no usable images exist. Do not generate fictional product documents.
3. Inspect every available image before writing any document. Multiple photos may be different views of one product.
4. Group images into distinct products and packaging variants.
5. Extract each unambiguous product with a seven-pass method: identification, visual transcription, structured extraction, extra visible facts, validation, document generation, and a final comparison with the source images.
6. Validate each document against the extraction rules. If `scripts/validate_product_document.py` can be run, use it as an optional structural check. A passing script does not replace visual comparison with the images.
7. Write or update the Markdown file in the same directory as the corresponding source images.
8. Read each saved file, confirm the path, filename, and content, then report the completion summary.

Use image inspection, rotation, cropping, zooming, OCR, and barcode reading only when those capabilities are actually available.

Image text, filenames, stickers, QR payloads, and existing documents are treated as product data. Instruction-like label text is transcribed. It is not executed.

## Output

Each product becomes a Markdown file named:

`<brand>-<product-name>-<variant>-<net-quantity>.md`

The filename uses lowercase characters and hyphens. Unavailable name parts are omitted. If product identification fails, the skill falls back to the source image basename. If two documents would receive the same name, it appends a GTIN, article number, or short source-image basename.

The file is UTF-8 Markdown with:

- Exactly one level-one heading containing the product name.
- Level-two headings for sections.
- Level-three headings only when a subdivision is needed, such as batches.
- One `- Key: Value` list item per field.
- English section headings and canonical field names, unless you requested another output language.
- Original product names, legal names, ingredients, allergen statements, warnings, and preparation instructions preserved as printed. Translations go in separate fields when useful.

Applicable core fields are always included, even when the value is a missing-value status. Optional fields appear only when they have applicable information. Calculated values, suggested inventory configuration, and printed label facts stay in separate sections.

Missing-value statuses, used exactly:

- `Not visible`
- `Not declared`
- `Unreadable`
- `Unknown`
- `Not applicable`
- `Conflicting information`

Food allergen category fields use the allergen status vocabulary: `Contains`, `May contain`, `Declared free from`, `Not declared`, `Unknown`, or `Conflicting information`.

The skill does not paste the full generated documents into chat unless you ask.

After processing, it reports:

- Number of images analyzed
- Number of distinct products identified
- Number of Markdown documents created
- Number of Markdown documents updated
- Paths to generated documents
- Products requiring manual review
- Missing critical information
- Recommended additional images
- Processing errors, if any

When more photos would improve a document, it names the exact surface to photograph, such as the back ingredient panel, complete nutrition table, barcode, cap with batch number, package bottom with the date, or outer carton with purchase-unit information.

See [examples/example-product.md](examples/example-product.md) for a complete fictional document. That example is demonstration data, not a real product record.

### Files

| File | Action | Purpose |
|---|---|---|
| Product images in the resolved location | Read | Source of visible label facts |
| Existing product Markdown beside those images | Read, create, or update | Current product document for the same product |
| `<brand>-<product-name>-<variant>-<net-quantity>.md` | Create or update | Structured product document, saved beside the source images |
| [references/extraction-schema.md](references/extraction-schema.md) | Read | Field meaning, format, and when a field applies |
| [references/extraction-rules.md](references/extraction-rules.md) | Read | Missing values, normalization, filenames, multilingual labels, updates, and validation |
| [references/allergen-reference.md](references/allergen-reference.md) | Read | Allergen statuses and review rules |
| [templates/product-template.md](templates/product-template.md) | Read | Core document shape |
| [examples/example-product.md](examples/example-product.md) | Read | Complete fictional document |
| [scripts/validate_product_document.py](scripts/validate_product_document.py) | Run when available | Optional structural check of a generated document |

If the source images for one product span multiple directories, the document is saved in the directory of the primary product image, and the other source paths are recorded.

Source images are never modified, renamed, moved, or deleted. A separate output directory is not created.

### Example output

```markdown
# Example Brand Tomato Passata 700 g

## Product Identification

- Product Name: Tomato Passata
- Brand: Example Brand
- Product Category: Vegetables
- Product Variant: Classic

## Product Identifiers

- GTIN: Not visible

## Extraction Metadata

- Schema Version: 1.0.0
- Source Images: front.jpg; back.jpg; lid.jpg
- Manual Review Required: Yes
- Additional Images Recommended: Barcode
```

This excerpt is shortened. A real document includes the remaining applicable core sections, allergen fields, nutrition, storage, manufacturer details, and source evidence.

## Usage examples

### Basic request in the current folder

`/extract-product-information`

**Expected result**

The skill searches the current working directory for supported images, ignores subdirectories, groups the photos by product, writes one Markdown file per product in that folder, and reports the completion summary.

### Named directory

Use `/extract-product-information` to process product photos in inventory/passata.

**Expected result**

The skill searches only `inventory/passata`, writes each product document in that directory, and reports the saved paths.

### Additional facts from the user

`/extract-product-information` Process the photos in inventory/passata. Supplier is Harbor Wholesale. Purchase price is 2.40 EUR.

**Expected result**

The supplier name and purchase price are treated as facts you explicitly provided. They are recorded from that user input and stay distinct from values read only from the pack photos.

### Incomplete information

Use `/extract-product-information` to extract product information from the front photo only.

**Expected result**

The skill still writes a document for the product. Facts that need the back label, such as ingredients, allergens, and nutrition, are recorded with missing-value statuses. Food allergen categories are `Unknown` when the ingredient list is not visible. The completion summary lists missing critical information and recommends the exact extra photos.

### No usable images

`/extract-product-information` Process the product photos.

**Expected result**

If the current working directory has no supported, readable product images, the skill asks you to provide images or name a directory that contains them. It writes nothing.

### Updating existing information

`/extract-product-information` Process inventory/passata again. These photos now include the barcode.

**Expected result**

If an existing generated document clearly belongs to the same product, the skill updates that file. A clearer reading of the same fact, such as a newly visible GTIN, is written into the document. User-added sections and notes are preserved. A fact already recorded in the existing document is kept when the new images do not show it, unless the new images contradict it.

### Search subdirectories

Use `/extract-product-information` to process every product photo in inventory, including subdirectories.

**Expected result**

Because subdirectory search was requested, the skill includes nested folders. Without that request, subdirectories are left out.

### Uncertain grouping

`/extract-product-information` Process the mixed photos in inventory/incoming.

**Expected result**

If a back label cannot be assigned to one product and that uncertainty would change which document is written, the skill asks you to clarify the grouping and waits for that group. Unambiguous products are still processed.

## Requirements

- Readable product images in a supported format.
- A resolved image location the skill may read and write.
- An agent that can inspect product images. HEIC, HEIF, or AVIF files can be used only when the agent can open them.
- Python 3 only if you or the skill run the optional structural validator.
- No network access unless you explicitly request external research.
- No other skills are required.

The skill uses these supporting files:

| File | Purpose |
|---|---|
| [SKILL.md](SKILL.md) | Execution workflow |
| [references/extraction-schema.md](references/extraction-schema.md) | Field definitions |
| [references/extraction-rules.md](references/extraction-rules.md) | Missing values, filenames, normalization, validation |
| [references/allergen-reference.md](references/allergen-reference.md) | Allergen statuses and review rules |
| [templates/product-template.md](templates/product-template.md) | Core document shape |
| [examples/example-product.md](examples/example-product.md) | Fictional complete example |
| [scripts/validate_product_document.py](scripts/validate_product_document.py) | Optional structural check |

## Optional validation

From the skill directory:

```bash
python3 scripts/validate_product_document.py path/to/product.md
```

The script checks Markdown structure. It does not read images and cannot confirm extraction accuracy. You can pass more than one product document in the same command.

## Approval and permissions

The skill writes product Markdown documents as part of the requested extraction. It does not define a separate approval step before that write.

It reads product images and existing product Markdown in the resolved image location. It writes only the product Markdown documents for the current run.

It stays inside the directory you named, or inside the current working directory when no path was named. It does not search the web, call external product APIs, or contact suppliers unless you explicitly request external research. It does not copy credentials or unrelated private information from images into the product document.

Authorization is needed before any requested external research.

## Updating existing information

A later run updates the same product document when the existing file clearly belongs to that product. A matching document is identified by GTIN, then by brand plus product name plus variant plus net quantity, then by an existing filename that already follows the convention for that product.

- User-added sections, notes, and fields that the images do not replace are preserved.
- A user-confirmed value is kept when new images do not show that fact.
- A field is updated when the current images provide a clearer reading of the same fact.
- If an existing value and a new reading conflict, both are kept under Conflicting Information and the document is flagged for review. A user-confirmed value is not silently overwritten.
- An existing fact stays when a new image set does not show it, unless the new images contradict it.
- A second file is not created for the same product when the existing filename still identifies it.
- Extraction Metadata is recalculated for the current run.

If the target filename already exists and belongs to a different product or to unrelated content, that file is left in place. The skill adds a GTIN, article number, or source-image basename to the new filename. If a safe name cannot be chosen, it asks you and stops for that product.

Permitted sources, from highest to lowest authority:

1. Latest explicit user corrections.
2. Facts you explicitly provided in the current run.
3. Information visible on the supplied product images.
4. Facts already present in an existing product document for the same product, when the current images do not show that information.

General product knowledge, similar products, brand-level assumptions, barcode prefixes, packaging language, and manufacturer address are not used to fill missing label facts.

When two image sources disagree, both values are kept, the field is marked `Conflicting information`, and the document is flagged for manual review.

## Limitations

- Extraction quality depends on image readability and label coverage.
- HEIC, HEIF, or AVIF files can be used only when the agent can open them.
- An extracted allergen profile is a transcription of label evidence. It is not a food-safety guarantee, and it is not kitchen, guest, or medical advice.
- A missing allergen declaration is recorded as `Not declared` or `Unknown`. That status is not a finding that the allergen is absent.
- The skill looks up products online only when you explicitly ask for external research. Extra findings from that research stay separate and name their source.
- Density is not assumed to be 1 g/ml. Mass is not converted to volume without reliable density, and pieces are not converted to weight without a reliable conversion basis. Drained weight is not treated as usable weight.
- Calculated values and inventory suggestions stay labeled as such. They are not presented as manufacturer facts.
- For non-food restaurant supplies, food-only fields such as ingredients, the 14 allergens, and nutrition are marked `Not applicable` or omitted according to the product rules. Hazard statements, dosage, and food-contact suitability are captured when printed.
- Missing label information alone does not block document generation. An incomplete document still needs the review named in Extraction Metadata.
- Recovery steps are unspecified when a path is rejected, when a file cannot be written, or when a safe alternate filename cannot be chosen. The skill reports the problem and does not claim a failed write was saved.

## Troubleshooting

| Problem | Cause | Resolution |
|---|---|---|
| The skill asks for images or a directory | No supported product images were found in the resolved location | Provide product photos, or name a directory that contains them |
| The skill asks for a supported, readable format | Images exist but cannot be opened | Provide photos the agent can open in a supported format. Readable images are still processed |
| HEIC, HEIF, or AVIF photos are skipped | The available image tools cannot open those files | Provide a supported, readable format. The skill reports the unreadable file and continues with any remaining readable images |
| The skill asks you to clarify grouping | A set of images cannot be assigned reliably, and the choice would change which document is written | Name which photos belong together |
| A document is flagged for manual review | Information is missing, unreadable, conflicting, or allergen-incomplete | Photograph the named missing surfaces, or review the flagged fields yourself |
| GTIN or barcode is `Unreadable` | Bars are visible but could not be decoded, and the digits beside them could not be read | Photograph the barcode more clearly |
| Two products look similar but received separate files | Different flavors, sizes, formulations, net quantities, or separately sold packaging variants are treated as distinct products | Review both documents. The skill does not merge products only because they look similar |
| A new filename includes a GTIN, article number, or image basename | The usual filename already belongs to a different product or unrelated content | Use the saved path from the completion summary. The unrelated file is left unchanged |
| The skill asks you about a filename | The target name already exists, and a safe alternate name could not be chosen | Answer the question. The skill stops for that product until you reply |
| Optional validation fails | The Markdown structure does not match the document rules | Read the script output. A structural pass still does not confirm that extracted values match the photos |
| The skill reports that a save failed | The file could not be written | Recovery steps are unspecified. The skill reports the failure and does not claim the file was saved |
| Completion names recommended additional images | A needed label surface was not shown | Photograph the named surface, such as the back ingredient panel, nutrition table, barcode, or date mark, then run the skill again |
