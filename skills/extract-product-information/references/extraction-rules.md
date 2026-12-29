# Extraction rules

Schema version: `1.0.0`.

These rules govern discovery, grouping, filenames, missing values, Markdown format, normalization, multilingual labels, updates, and validation.

## Image discovery

Search for files whose extension is one of: `jpg`, `jpeg`, `png`, `webp`, `heic`, `heif`, `tif`, `tiff`, `bmp`, `avif`. Match the extension case-insensitively.

Do not treat PDF files, screenshots of unrelated screens, or Markdown files as product images.

If a HEIC, HEIF, or AVIF file cannot be opened with the available image tools, report that file and continue with readable images. If no image can be opened, stop and ask for a supported format.

## Product grouping

Use this evidence, in roughly this order:

1. Identical GTIN or barcode
2. Same brand, product name, variant, and net quantity
3. Same article number
4. Same packaging design plus matching label facts

Different net quantities are different products, even when brand and name match.

A multipack and a separately sold single unit are different packaging variants.

When the front of one brand and the back of another brand are mixed in one folder, split them. If a back label cannot be assigned reliably, ask the user.

## Filename rules

Pattern: `<brand>-<product-name>-<variant>-<net-quantity>.md`

Rules:

- Use lowercase characters.
- Use hyphens instead of spaces.
- Remove unsupported filesystem characters: `/ \ : * ? " < > |`
- Transliterate accented characters where practical: `Pomodori Pelati` stays readable as `pomodori-pelati`; `Käse` becomes `kaese` or `kase`. Prefer a readable ASCII transliteration.
- Omit unavailable components.
- Avoid redundant words. Do not repeat the brand inside the product name when the brand is already the first component.
- Include a GTIN or article number when needed to prevent collisions.
- Fall back to the source image basename if product identification fails.
- Never overwrite an unrelated file.

Examples:

- `barilla-spaghetti-no-5-500g.md`
- `mutti-pomodori-pelati-2500g.md`
- `heinz-tomato-ketchup-1l.md`
- `alpro-oat-barista-1l.md`

If two documents would receive the same name, append the GTIN or article number. If that is unavailable, append a short source-image basename.

## Missing values

Use these statuses exactly:

| Status | Use when |
| --- | --- |
| `Not visible` | The relevant label area is not shown in the images |
| `Not declared` | The relevant label area is visible and readable, but the information is not stated |
| `Unreadable` | The information appears to exist but cannot be read |
| `Unknown` | The value cannot be reliably determined |
| `Not applicable` | The field does not apply to the product |
| `Conflicting information` | Multiple sources provide incompatible values |

Never use empty strings, placeholder dashes, invented values, or `N/A`.

Allergen category fields use the allergen vocabulary, not this table, except that the mapping in `allergen-reference.md` still applies.

## Markdown format

- UTF-8.
- Exactly one `#` heading with the product name.
- `##` for sections.
- `###` only for needed subdivisions, such as batches or nutrition notes.
- Every data field is one unordered list item: `- Key: Value`
- One key-value pair per line.
- Split on the first colon-space when parsing.
- Stable descriptive English field names.
- Unique keys within each section.
- Blank line between headings and lists.
- Blank line between sections.
- No tables, YAML frontmatter, JSON documents, bold keys, checkboxes, emojis, conversational text, or code fences.
- Preserve original label wording in dedicated fields.
- Keep values on one line where possible.
- Represent line breaks in original text as `\n`.
- Use semicolon-separated values for simple multi-value fields.
- Use numbered keys for repeated complex records when a subdivision is not clearer, for example `Batch Number 1` and `Batch Number 2`. Prefer `### Batch 1` when several batch fields repeat.

Do not create empty sections.

## Normalization

Preferred normalized units: `g`, `kg`, `ml`, `l`, `mg`, `µg`, `cm`, `mm`, `°C`, `kJ`, `kcal`, `%`, `pcs`.

- Preserve original quantities separately when normalization changes them.
- Use a decimal point in normalized numerical values.
- Preserve original decimal separators in verbatim transcriptions.
- Use a space between numerical values and conventional measurement units.
- Use ISO 8601 for unambiguous normalized dates.
- Use ISO 4217 currency codes when the currency is identifiable.
- Preserve leading zeros in identifiers.
- Preserve measurement precision.
- Do not introduce false precision.
- Never replace missing numeric information with zero.
- Never convert mass to volume without reliable density information.
- Never convert pieces to weight without a reliable conversion basis.
- Never calculate exact values from approximate or ambiguous inputs without preserving their uncertainty.

Examples:

- Original Net Quantity: `2,5 kg`
- Normalized Net Quantity: `2500 g`
- Original Net Volume: `0,75 l`
- Normalized Net Volume: `750 ml`
- Original Best Before Date: `31.12.2027`
- Best Before Date: `2027-12-31`

`1 l` may be normalized to `1000 ml`. `1 kg` may be normalized to `1000 g`. Do not convert `1 l` to `1000 g`.

## Multilingual labels

Support labels in multiple languages, including English, German, French, Italian, Spanish, Dutch, Portuguese, and Polish.

- Keep original names, ingredients, allergen statements, warnings, and instructions.
- Add translations in separate fields when useful.
- Do not duplicate identical information unnecessarily across languages.
- If declarations in different languages disagree, preserve both and flag the inconsistency.

Example:

- Original Ingredient Declaration: Tomaten, Salz, Säuerungsmittel: Citronensäure
- Ingredient Declaration English: Tomatoes, salt, acidifier: citric acid

## Quantity and multipack rules

- Record net weight and drained weight as separate fields when both are printed.
- Record gross weight separately from net weight.
- For a multipack, record Units per Package, Individual Unit Weight or Volume, and Net Quantity of the retail pack.
- Total Base Unit Quantity is the retail-pack quantity in the base unit when that conversion is supported.
- Do not treat a carton photo as changing the retail net quantity unless the document is for the carton as the sold unit.

## Date rules

- Best-before and use-by remain distinct fields.
- If only a coded date is visible and the format is printed nearby, use the printed format.
- If the format is not printed and the reading is ambiguous, keep the original marking and set the normalized field to `Unknown`.
- Never guess a missing day, month, or year.

## Barcode rules

- Record only digits that were read.
- Never guess a missing digit.
- When a full EAN-13, EAN-8, or UPC-A value was read, validate the check digit if the calculation can be done. If the check digit fails, keep the read value, record the failed check in Conflicting Information or Unreadable Information as appropriate, and flag review.
- A matching printed number beside the bars may confirm a reading. It does not authorize inventing unreadable bars.

## Update rules

When an existing Markdown file clearly belongs to the same product:

- Update extracted fields from the current images.
- Keep user-added sections and notes.
- Keep an existing value when the current images do not show that fact.
- If the existing file has a user correction that the images contradict, keep the user value, record the image value under Conflicting Information, and flag review.
- Recalculate Extraction Metadata for the current run.
- Do not change Source Images to omit images that were used.

Identify a matching document by GTIN, then by brand plus product name plus variant plus net quantity, then by an existing filename that already follows the convention for that product.

## Non-food adaptation

For non-food restaurant supplies:

- Keep identification, identifiers, packaging, quantity, manufacturer, storage or handling, pricing, sustainability, and product-specific supply fields.
- Set food-only core fields to `Not applicable` when the template requires a value, or omit optional food sections.
- Capture hazard symbols, dosage, dilution, food-contact suitability, and safety warnings.
- Do not invent food allergen or nutrition data.

## Validation checklist

### Product validation

- All source images belong to the correct product.
- Product variants have not been mixed.
- Packaging quantities are consistent.
- Product identifiers are internally consistent.
- Barcode check digits are validated where applicable and possible.

### Quantity validation

- Package count and individual quantities are consistent.
- Unit conversions are correct.
- Drained weight is distinguished from net weight.
- Gross weight is distinguished from net weight.
- Unsupported mass-to-volume conversions have not been made.

### Nutrition validation

- Every nutritional value has a clear reference quantity.
- Per-serving and per-100-unit values are separated.
- Prepared and unprepared values are separated.
- Units are consistent.
- Numerical values have been checked for transcription errors.
- Apparent inconsistencies are flagged without changing source values.

### Allergen validation

- Ingredients have been checked for allergen evidence.
- All applicable allergen categories have been considered.
- Precautionary declarations are preserved.
- Free-from claims have not been inferred.
- Missing label areas are recognized.
- Contradictions are flagged.
- Manual review is requested when necessary.

### Document validation

- All applicable core fields are present.
- Additional visible information has been captured.
- All field names are consistent with the schema.
- The Markdown syntax is valid.
- No section has duplicate keys.
- No empty sections exist.
- No unsupported information has been introduced.
- Source image references are correct.
- The file is saved in the correct directory.

## Optional structural validator

From the skill directory:

```bash
python3 scripts/validate_product_document.py /path/to/product.md
```

The script checks document structure. It does not read product images and cannot confirm extraction accuracy.
