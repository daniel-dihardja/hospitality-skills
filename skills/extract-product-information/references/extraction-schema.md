# Extraction schema

Schema version: `1.0.0`.

This schema is the minimum set of information to look for. It is never a maximum. If the images show a relevant fact that has no field here, add a descriptive field or section.

Use the canonical English field names below. Keep the same field name for the same fact across products.

Each section is a coherent group of related fields. Omit an optional section when it has no applicable information. Do not create empty sections.

Core fields must appear when they apply to the product, even if the value is a missing-value status. Optional fields appear only when they have applicable information.

For non-food restaurant supplies, adapt core fields to the product's actual use. Food-only core fields such as ingredients, the 14 allergens, and nutrition become `Not applicable` or are omitted according to the rules in each section.

Missing-value vocabulary and formatting rules are defined in [extraction-rules.md](extraction-rules.md). Allergen statuses are defined in [allergen-reference.md](allergen-reference.md).

## Core fields

Always include these when applicable:

- Product Name
- Brand
- Product Category
- Product Variant
- GTIN
- Net Quantity
- Units per Package
- Base Unit
- Original Ingredient Declaration
- All 14 default allergen categories for food products
- Nutrition Reference Quantity
- Energy
- Fat
- Saturated Fat
- Carbohydrates
- Sugars
- Protein
- Salt
- Storage Instructions
- Storage After Opening
- Best Before Date
- Use By Date
- Batch Number
- Manufacturer Name
- Country of Origin
- Source Images
- Manual Review Required

Energy means Energy kJ and Energy kcal when either is in scope. Include both when the nutrition panel is in scope.

## 7.1 Product Identification

Use for every product.

| Field | Meaning | Format | Core |
| --- | --- | --- | --- |
| Product Name | Common product name used for the document heading | Original wording, English if the label provides it | Yes |
| Original Product Name | Name as printed, in the original language | Verbatim | No |
| Brand | Brand name | Verbatim | Yes |
| Sub-brand | Named sub-brand or range owner | Verbatim | No |
| Legal Product Name | Legal or regulated sales name | Verbatim | No |
| Product Description | Short description printed on the pack | Verbatim or close transcription | No |
| Product Category | Broad category such as Vegetables, Dairy, Beverages, Cleaning | English category name | Yes |
| Product Subcategory | Narrower category | English | No |
| Product Type | Type within the subcategory | English or label wording | No |
| Product Variant | Flavor, style, or other variant | Label wording; `Not declared` if none | Yes |
| Flavor | Flavor name when distinct from variant | Verbatim | No |
| Product Line | Named product line | Verbatim | No |
| Quality Grade | Grade printed on the pack | Verbatim | No |
| Product Form | Whole, sliced, powder, concentrate, and similar | Label wording | No |
| Physical State | Solid, liquid, paste, frozen, and similar | Label wording | No |
| Processing Method | Pasteurized, smoked, dried, and similar | Label wording | No |
| Intended Use | Stated use, such as cooking, frying, or professional kitchen | Label wording | No |
| Label Languages | Languages present on the inspected labels | Semicolon-separated English language names | No |

## 7.2 Product Identifiers

Preserve identifiers as strings, including leading zeros. Include decoded barcode or QR content only when it was actually read or decoded.

| Field | Meaning | Format | Core |
| --- | --- | --- | --- |
| GTIN | Global Trade Item Number | Digit string | Yes |
| EAN-13 | EAN-13 value when that is the barcode type | 13-digit string | No |
| EAN-8 | EAN-8 value | 8-digit string | No |
| UPC | UPC value | Digit string | No |
| Barcode Type | EAN-13, EAN-8, UPC-A, ITF-14, and similar | Name of the symbology actually seen | No |
| Barcode Value | Value read from the barcode | Digit or character string | No |
| Manufacturer Article Number | Maker's article number | String | No |
| Supplier Article Number | Supplier's article number | String | No |
| SKU | Stock keeping unit if printed | String | No |
| Product Reference Number | Other product reference | String | No |
| Material Number | Material number if printed | String | No |
| QR Code Content | Decoded QR payload | Verbatim decoded text | No |
| Data Matrix Content | Decoded Data Matrix payload | Verbatim decoded text | No |
| Other Identifiers | Additional identifiers | `name=value` pairs, semicolon-separated | No |

If a barcode is visible but cannot be decoded, set Barcode Value to `Unreadable` and GTIN to `Unreadable` unless the digits are printed and readable beside the bars.

## 7.3 Packaging Information

| Field | Meaning | Format | Core |
| --- | --- | --- | --- |
| Packaging Type | Bottle, pouch, can, carton, bag, tray, and similar | Label or visible form | No |
| Packaging Material | Glass, PET, steel, paperboard, and similar | Visible or declared material | No |
| Primary Packaging | Packaging in direct contact with the product | Description | No |
| Secondary Packaging | Outer box, wrap, or crate | Description | No |
| Closure Type | Cap, lid, cork, zip, and similar | Description | No |
| Resealable | Whether the pack is stated or clearly made to reseal | `Yes`, `No`, or missing-value status | No |
| Packaging Format | Single, multipack, bag-in-box, and similar | Description | No |
| Packaging Dimensions | Printed or measurable pack dimensions | Original units; do not invent measurements from photos | No |
| Package Count | Number of retail packages described | Integer plus unit if printed | No |
| Units per Package | Individual units in the retail pack | Integer | Yes |
| Packages per Carton | Retail packs per outer carton | Integer | No |
| Units per Carton | Individual units per carton | Integer | No |
| Cartons per Pallet | Cartons per pallet | Integer | No |
| Individual Unit Description | What one unit is | Description | No |
| Returnable Packaging | Returnable or one-way | Label wording | No |
| Deposit Information | Deposit scheme text or amount | Original wording and currency | No |

For a single bottle or jar with no inner units, Units per Package is `1`.

## 7.4 Quantity and Inventory

Distinguish printed inventory information from suggested inventory configuration. Suggested values belong only in Suggested Restaurant Inventory Configuration.

Never assume drained weight equals usable weight. Never assume a density of 1 g/ml.

| Field | Meaning | Format | Core |
| --- | --- | --- | --- |
| Net Quantity | Declared net quantity | Original value and unit | Yes |
| Net Weight | Declared net weight | Original value and unit | No |
| Gross Weight | Gross weight if declared | Original value and unit | No |
| Drained Weight | Drained weight if declared | Original value and unit | No |
| Net Volume | Declared net volume | Original value and unit | No |
| Individual Unit Weight | Weight of one inner unit | Value and unit | No |
| Individual Unit Volume | Volume of one inner unit | Value and unit | No |
| Number of Pieces | Piece count | Integer | No |
| Number of Portions | Declared portion count | Number | No |
| Serving Size | Declared serving size | Value and unit | No |
| Purchase Unit | Printed purchase unit | Unit name | No |
| Inventory Unit | Printed inventory unit | Unit name | No |
| Consumption Unit | Printed consumption unit | Unit name | No |
| Base Unit | Base unit used for this document | `g`, `ml`, or `pcs` when appropriate | Yes |
| Quantity per Purchase Unit | Quantity in one purchase unit | Value and unit | No |
| Quantity per Inventory Unit | Quantity in one inventory unit | Value and unit | No |
| Total Base Unit Quantity | Net quantity expressed in the base unit | Normalized value and unit | No |
| Minimum Order Quantity | Printed minimum order quantity | Value and unit | No |
| Density | Declared density | Value and unit | No |
| Edible Quantity | Declared edible quantity | Value and unit | No |
| Usable Quantity | Declared usable quantity | Value and unit | No |
| Yield Percentage | Declared yield | Percentage | No |
| Waste Percentage | Declared waste | Percentage | No |

If net quantity is a weight, Net Weight may repeat that printed fact. If net quantity is a volume, Net Volume may repeat it. Do not invent the other measure.

## 7.5 Unit Conversions

Include this section only when a conversion is supported by reliable input data.

Prefer grams for mass, milliliters for volume, and pieces for countable products.

| Field | Meaning | Format |
| --- | --- | --- |
| Original Quantity | Quantity before conversion | Original value and unit |
| Original Unit | Unit before conversion | Unit |
| Normalized Quantity | Converted quantity | Decimal point; no false precision |
| Normalized Unit | Target unit | Preferred SI or `pcs` |
| Purchase Unit Conversion | Conversion into the purchase unit | Equation or statement |
| Inventory Unit Conversion | Conversion into the inventory unit | Equation or statement |
| Consumption Unit Conversion | Conversion into the consumption unit | Equation or statement |
| Individual Unit Conversion | Conversion for one inner unit | Equation or statement |
| Portion Conversion | Conversion for one portion | Equation or statement |
| Weight Conversion | Mass conversion | Equation or statement |
| Volume Conversion | Volume conversion | Equation or statement |
| Conversion Formula | Formula used | Plain formula |
| Conversion Source | Printed declaration, user input, or calculation from printed values | Short source note |

## 7.6 Ingredients

Preserve the complete original ingredient declaration. Preserve order, nested ingredients, percentages, punctuation, and emphasis such as allergen highlighting when it can be represented in plain text.

Do not simplify or omit compound ingredients.

| Field | Meaning | Format | Core |
| --- | --- | --- | --- |
| Original Ingredient Declaration | Full declaration as printed | Verbatim; use `\n` for line breaks | Yes for food |
| Ingredient List | Parsed list in original order | Semicolon-separated, nested items kept | No |
| Main Ingredients | Principal ingredients named or clearly leading the list | Semicolon-separated | No |
| Compound Ingredients | Compound ingredients with their nested lists | Verbatim nested wording | No |
| Ingredient Percentages | Declared percentages | Ingredient and percentage pairs | No |
| Characterizing Ingredients | QUID or characterizing ingredients | Verbatim | No |
| Added Ingredients | Ingredients described as added | Semicolon-separated | No |
| Processing Aids | Declared processing aids | Semicolon-separated | No |
| Ingredient Origin | Origin stated for ingredients | Verbatim | No |
| Ingredient Notes | Other ingredient notes | Verbatim | No |
| Ingredient Declaration English | English translation when the original is not English | Translation; keep original in Original Ingredient Declaration | No |

For non-food products, Original Ingredient Declaration is `Not applicable` unless the label has a composition declaration. A composition declaration may be recorded in a product-specific section instead.

## 7.7 Food Additives

Preserve additive names and identification numbers when available. Do not invent an additive class that cannot be established from the label or from the printed E-number and name together.

Include this section when additives are listed or declared absent. Omit it when the ingredient area is not visible and no additive information exists; record that gap in Extraction Metadata.

| Field | Meaning | Format |
| --- | --- | --- |
| Additives | All declared additives | Semicolon-separated names and numbers |
| E-Numbers | Declared E-numbers | Semicolon-separated |
| Preservatives | Additives identified as preservatives on the label | Semicolon-separated |
| Antioxidants | Label-identified antioxidants | Semicolon-separated |
| Colorants | Label-identified colorants | Semicolon-separated |
| Flavorings | Declared flavorings | Verbatim |
| Flavor Enhancers | Label-identified flavor enhancers | Semicolon-separated |
| Emulsifiers | Label-identified emulsifiers | Semicolon-separated |
| Stabilizers | Label-identified stabilizers | Semicolon-separated |
| Thickeners | Label-identified thickeners | Semicolon-separated |
| Sweeteners | Label-identified sweeteners | Semicolon-separated |
| Acidity Regulators | Label-identified acidity regulators | Semicolon-separated |
| Raising Agents | Label-identified raising agents | Semicolon-separated |
| Anti-caking Agents | Label-identified anti-caking agents | Semicolon-separated |
| Other Additives | Remaining additives | Semicolon-separated |

## 7.8 Allergens

Follow [allergen-reference.md](allergen-reference.md). For every food product, include all 14 category fields.

Also include when applicable:

- Additional Allergens
- Explicit Allergen Declaration
- Precautionary Allergen Declaration
- Cross-contamination Warning
- Allergen-Free Claims
- Allergen Evidence
- Allergen Label Completeness
- Allergen Review Required

## 7.9 Nutritional Information

Never mix values from different reference quantities or preparation states. Create a separate level-two section for each basis, for example:

- Nutritional Information per 100 g
- Nutritional Information per 100 ml
- Nutritional Information per Serving
- Nutritional Information per Individual Unit
- Nutritional Information per Package
- Nutritional Information as Prepared
- Nutritional Information as Drained

In each such section, repeat Nutrition Reference Quantity, Nutrition Reference Unit, and Product State.

Preserve less-than signs, trace values, approximate values, and original units.

Core nutrition fields apply when a nutrition panel is in scope for the product. If the panel is not visible, still include the core nutrition fields with `Not visible` or `Unknown`. If the product is a non-food supply, nutrition fields are `Not applicable`.

| Field | Meaning | Format | Core |
| --- | --- | --- | --- |
| Nutrition Reference Quantity | Quantity the values refer to | Value and unit | Yes |
| Nutrition Reference Unit | Unit of that reference | `g`, `ml`, serving, and similar | No |
| Product State | As sold, as prepared, as drained | Label wording | No |
| Energy kJ | Energy in kilojoules | Value and `kJ` | Yes, as Energy |
| Energy kcal | Energy in kilocalories | Value and `kcal` | Yes, as Energy |
| Fat | Total fat | Value and unit | Yes |
| Saturated Fat | Saturated fat | Value and unit | Yes |
| Monounsaturated Fat | Monounsaturated fat | Value and unit | No |
| Polyunsaturated Fat | Polyunsaturated fat | Value and unit | No |
| Trans Fat | Trans fat | Value and unit | No |
| Carbohydrates | Carbohydrate | Value and unit | Yes |
| Sugars | Sugars | Value and unit | Yes |
| Added Sugars | Added sugars | Value and unit | No |
| Polyols | Polyols | Value and unit | No |
| Starch | Starch | Value and unit | No |
| Fiber | Fiber | Value and unit | No |
| Protein | Protein | Value and unit | Yes |
| Salt | Salt | Value and unit | Yes |
| Sodium | Sodium | Value and unit | No |
| Cholesterol | Cholesterol | Value and unit | No |
| Alcohol | Alcohol | Value and unit | No |
| Water | Water | Value and unit | No |
| Other Nutrients | Other declared nutrients | Name and value pairs | No |
| Reference Intake Percentages | RI or GDA percentages | Nutrient and percentage pairs | No |

## 7.10 Vitamins and Minerals

Include this section when micronutrients or nutrient reference values are declared. Include additional nutrients when available.

Fields: Vitamin A, Vitamin B1, Vitamin B2, Vitamin B3, Vitamin B5, Vitamin B6, Vitamin B7, Vitamin B9, Vitamin B12, Vitamin C, Vitamin D, Vitamin E, Vitamin K, Calcium, Iron, Magnesium, Phosphorus, Potassium, Zinc, Iodine, Selenium, Copper, Manganese, Other Micronutrients, Nutrient Reference Values.

Record the declared value, unit, and reference quantity. If a vitamin section uses a different basis from the main nutrition section, say so in that field or create a basis-specific subsection.

## 7.11 Dietary Characteristics

Distinguish explicit manufacturer claims from inferred characteristics. Record inferred characteristics only in a clearly labeled field such as Dietary Characteristic Notes, and only when the inference is unavoidable for inventory tagging. Prefer Dietary Claim Evidence.

Do not infer certification. Do not infer dietary suitability solely from the absence of an ingredient. Do not treat lactose-free as milk-free. Do not treat gluten-free as wheat-free.

Fields: Vegetarian, Vegan, Pescatarian, Gluten-Free, Lactose-Free, Dairy-Free, Egg-Free, Nut-Free, Soy-Free, Sugar-Free, No Added Sugar, Low Fat, Low Sodium, High Protein, High Fiber, Organic, Halal, Kosher, Non-GMO, Other Dietary Claims, Dietary Claim Evidence.

For claim fields, use `Declared` with the original wording when the claim is printed, or omit the field when no claim is present. Do not write `Yes` for an inferred diet.

## 7.12 Storage and Handling

Preserve original safety instructions exactly. Never invent storage temperatures or shelf-life recommendations.

| Field | Meaning | Format | Core |
| --- | --- | --- | --- |
| Storage Instructions | Full storage text | Verbatim | Yes |
| Storage Type | Ambient, chilled, frozen, and similar | Label wording | No |
| Minimum Storage Temperature | Printed minimum | Value and `°C` | No |
| Maximum Storage Temperature | Printed maximum | Value and `°C` | No |
| Recommended Storage Temperature | Printed recommended temperature | Value and `°C` | No |
| Refrigeration Required | Printed refrigeration requirement | Label wording or `Yes` / `No` only when stated | No |
| Freezing Instructions | Printed freezing text | Verbatim | No |
| Frozen Storage Temperature | Printed frozen temperature | Value and unit | No |
| Ambient Storage Conditions | Printed ambient conditions | Verbatim | No |
| Humidity Requirements | Printed humidity conditions | Verbatim | No |
| Light Protection | Printed light-protection text | Verbatim | No |
| Handling Instructions | Printed handling text | Verbatim | No |
| Storage After Opening | Printed after-opening storage | Verbatim | Yes |
| Refrigeration After Opening | Printed after-opening refrigeration | Verbatim | No |
| Shelf Life After Opening | Printed after-opening life | Original duration | Yes when declared; otherwise missing-value status if the after-opening area is in scope |
| Thawing Instructions | Printed thawing text | Verbatim | No |
| Refreezing Instructions | Printed refreezing text | Verbatim | No |
| Special Storage Requirements | Other storage requirements | Verbatim | No |
| Food Safety Warnings | Printed safety warnings | Verbatim | No |

Storage After Opening is a core field. If the after-opening area is not shown, use `Not visible`. If it is shown and no instruction is printed, use `Not declared`.

## 7.13 Shelf Life and Traceability

Keep best-before and use-by dates distinct. Preserve the original date format. Add ISO 8601 dates only when the original date is unambiguous. Never invent missing day, month, or year components.

When several batches are visible, create level-three headings such as `### Batch 1` and `### Batch 2` and repeat the batch-specific fields under each heading. Keep keys unique within each batch subdivision.

| Field | Meaning | Format | Core |
| --- | --- | --- | --- |
| Best Before Date | Best-before date | ISO 8601 if unambiguous; otherwise original or missing-value status | Yes |
| Use By Date | Use-by date | ISO 8601 if unambiguous; otherwise original or missing-value status | Yes |
| Expiration Date | Other expiration wording | Original or ISO 8601 if unambiguous | No |
| Production Date | Production date | Original or ISO 8601 if unambiguous | No |
| Packaging Date | Packaging date | Original or ISO 8601 if unambiguous | No |
| Freezing Date | Freezing date | Original or ISO 8601 if unambiguous | No |
| Harvest Date | Harvest date | Original or ISO 8601 if unambiguous | No |
| Batch Number | Batch or lot identifier | String | Yes |
| Lot Number | Lot identifier when distinct from batch | String | No |
| Serial Number | Serial number | String | No |
| Production Code | Production code | String | No |
| Production Facility Code | Facility code | String | No |
| Establishment Approval Number | Approval number | String | No |
| Identification Mark | Identification mark | Verbatim | No |
| Shelf Life | Declared unopened shelf life | Original duration | No |
| Date Format | Format of the printed date | Example such as `DD.MM.YYYY` | No |
| Date Marking Location | Where the date is printed | Description | No |
| Original Date Marking | Date as printed | Verbatim | No |
| Traceability Notes | Other traceability facts | Verbatim | No |

If a date is printed as `12.03.27` and the century or day-month order is ambiguous, keep Original Date Marking, set the normalized date field to `Unknown`, and flag review.

Use By Date is `Not applicable` when the product uses only a best-before mark and the date area is visible. Best Before Date is `Not applicable` when the product uses only a use-by mark and the date area is visible.

## 7.14 Preparation and Usage

Distinguish manufacturer instructions from calculated quantities. Calculated prepared quantities belong in Calculated and Derived Information.

Fields: Preparation Instructions, Cooking Instructions, Cooking Method, Cooking Temperature, Cooking Time, Preparation Time, Heating Instructions, Reheating Instructions, Defrosting Instructions, Dilution Ratio, Mixing Ratio, Required Additional Ingredients, Ready to Eat, Ready to Use, Cooking Required, Serving Suggestions, Recommended Portion Size, Preparation Yield, Prepared Product Quantity, Usage Restrictions, Safety Instructions.

Preserve original instruction wording. Put an English translation in a separate field when useful.

## 7.15 Manufacturer and Supplier

Do not assume the manufacturer, distributor, and supplier are the same organization.

| Field | Meaning | Format | Core |
| --- | --- | --- | --- |
| Manufacturer Name | Named manufacturer | Verbatim | Yes |
| Manufacturer Address | Manufacturer address | Verbatim | No |
| Manufacturer Country | Country named for the manufacturer | Country name | No |
| Producer Name | Producer if distinct | Verbatim | No |
| Producer Address | Producer address | Verbatim | No |
| Distributor Name | Distributor | Verbatim | No |
| Distributor Address | Distributor address | Verbatim | No |
| Supplier Name | Supplier from a supplier label, invoice sticker, or user input | Verbatim | No |
| Supplier Address | Supplier address | Verbatim | No |
| Importer Name | Importer | Verbatim | No |
| Importer Address | Importer address | Verbatim | No |
| Brand Owner | Brand owner | Verbatim | No |
| Responsible Food Business Operator | Named responsible operator | Verbatim | No |
| Customer Service | Customer-service text | Verbatim | No |
| Telephone | Telephone number | Verbatim | No |
| Email | Email address | Verbatim | No |
| Website | Website | Verbatim | No |
| Product Website | Product-specific URL | Verbatim | No |
| Contact Information | Other contact text | Verbatim | No |

## 7.16 Origin and Provenance

Do not derive product origin from a barcode prefix, language, or manufacturer address.

| Field | Meaning | Format | Core |
| --- | --- | --- | --- |
| Country of Origin | Declared country of origin | Country name or missing-value status | Yes |
| Country of Manufacture | Declared country of manufacture | Country name | No |
| Country of Packaging | Declared country of packaging | Country name | No |
| Ingredient Origin | Declared ingredient origin | Verbatim | No |
| Primary Ingredient Origin | Origin of the primary ingredient | Verbatim | No |
| Region of Origin | Region | Verbatim | No |
| Agricultural Origin | Agricultural origin statement | Verbatim | No |
| Farm Information | Farm name or code | Verbatim | No |
| Place of Production | Place of production | Verbatim | No |
| Protected Designation of Origin | PDO claim | Verbatim | No |
| Protected Geographical Indication | PGI claim | Verbatim | No |
| Traditional Speciality Guaranteed | TSG claim | Verbatim | No |
| Origin Claims | Other origin claims | Verbatim | No |

## 7.17 Certifications and Quality

Record only identifiable certifications and visible claims. Flag uncertain logos for manual verification.

Fields: Certifications, Organic Certification, Organic Control Body, Organic Control Number, Fairtrade Certification, Rainforest Alliance, MSC Certification, ASC Certification, Halal Certification, Kosher Certification, Vegan Certification, Vegetarian Certification, Gluten-Free Certification, Animal Welfare Certification, Quality Seals, Certification Numbers, Inspection Marks, Awards, Other Quality Claims.

If a logo is visible but the certification cannot be identified reliably, record `Uncertain logo` in the relevant field and set Manual Review Required to `Yes`.

## 7.18 Pricing and Purchasing

Extract only visible or user-provided prices. Calculate normalized prices only when quantity and pricing basis are unambiguous. Never assume a retail price is the restaurant's purchase price.

Fields: Purchase Price, Retail Price, Recommended Retail Price, Currency, Price per Unit, Price per Kilogram, Price per Liter, Price per Piece, Price per Portion, Price per Usable Quantity, Net Price, Gross Price, Tax Rate, Deposit Amount, Discount, Promotional Price, Supplier Name, Order Number, Pricing Date, Price Source.

Use ISO 4217 currency codes when the currency is identifiable. Keep Supplier Name here only when it is part of the pricing evidence; the manufacturer section remains the place for supplier identity.

## 7.19 Sustainability and Disposal

Fields: Recycling Instructions, Recycling Codes, Packaging Material Codes, Recyclable, Recycled Content, Reusable, Compostable, Biodegradable, Returnable, Deposit System, Disposal Instructions, Environmental Claims, Carbon Footprint, Sustainability Certifications, Sustainability Information.

Record codes such as `PAP 21` or `GL 70` as printed.

## 7.20 Product-Specific Information

Create additional sections when the product type needs them. The lists below are examples, not a closed set.

### Meat and Poultry

Animal Species, Cut, Breed, Fat Content, Meat Percentage, Bone-in, Skin-on, Maturation, Slaughter Country, Cutting Country, Rearing Country, Animal Welfare Information.

### Fish and Seafood

Commercial Species Name, Scientific Species Name, Catch Area, FAO Fishing Area, Fishing Method, Fishing Gear, Wild Caught, Farmed, Aquaculture Country, Glazing Percentage, Defrosted Product.

### Dairy Products

Milk Type, Animal Source, Fat Content, Fat in Dry Matter, Pasteurization, Homogenization, Rennet Type, Maturation Period, Live Cultures.

### Beverages

Alcohol by Volume, Alcohol Content, Caffeine Content, Carbonation, Juice Content, Brix, Vintage, Grape Variety, Serving Temperature, Beverage Concentration.

### Oils and Fats

Oil Type, Extraction Method, Refining Method, Acidity, Smoke Point, Frying Suitability, Hydrogenation.

### Fruit and Vegetables

Variety, Caliber, Size Classification, Quality Class, Ripeness, Harvest Information, Treatment Information, Waxing Information.

### Concentrates and Dry Products

Concentration, Dilution Ratio, Reconstitution Ratio, Water Requirement, Prepared Yield, Dry Matter, Hydration Ratio.

### Coffee and Tea

Variety, Roast Level, Grind Size, Blend, Growing Region, Processing Method, Brewing Instructions, Caffeine Content.

### Non-Food Restaurant Supplies

Product Material, Dimensions, Food Contact Suitability, Temperature Resistance, Dishwasher Suitability, Microwave Suitability, Product Capacity, Safety Warnings, Hazard Symbols, Usage Instructions, Dosage, Dilution Instructions.

For cleaning chemicals and similar supplies, capture hazard statements, signal words, and first-aid text when printed.

## 7.21 Marketing and Additional Product Information

Preserve meaningful information that does not fit previous sections. Prefer descriptive fields and sections over a single miscellaneous field.

Fields: Marketing Claims, Product Benefits, Special Features, Slogans, Brand Information, Product History, Promotional Information, Recipes, Usage Examples, Consumer Information, Additional Label Text, Other Relevant Information.

## 7.22 Calculated and Derived Information

Keep this section separate from printed facts. Calculate only values that are mathematically justified. Record formulas, inputs, and assumptions.

Fields: Normalized Net Quantity, Total Package Quantity, Quantity per Individual Unit, Calculated Number of Portions, Calculated Price per Base Unit, Calculated Price per Portion, Calculated Price per Kilogram, Calculated Price per Liter, Calculated Yield, Calculated Nutritional Values, Calculation Formulas, Calculation Inputs, Calculation Assumptions.

Never replace missing numeric information with zero. Never introduce false precision.

## 7.23 Suggested Restaurant Inventory Configuration

These fields are suggestions for restaurant operations. They are not manufacturer-provided information. Include this section when the product data supports operational suggestions.

Fields: Suggested Inventory Name, Suggested Inventory Category, Suggested Inventory Subcategory, Suggested Purchase Unit, Suggested Storage Unit, Suggested Consumption Unit, Suggested Base Unit, Suggested Unit Conversion, Suggested Storage Category, Suggested Portion Unit, Suggested Product Tags, Suggested Recipe Ingredient Name, Batch Tracking Recommended, Expiration Tracking Recommended, Suggested Stock Rotation Method.

Do not invent restaurant-specific stock levels, purchasing arrangements, supplier contracts, or operational policies.

Batch Tracking Recommended and Expiration Tracking Recommended may be `Yes` when the pack carries a batch or date mark. Suggested Stock Rotation Method may be `FEFO` when expiration or best-before tracking is recommended. These remain suggestions.

## 7.24 Extraction Metadata

Always include this section.

| Field | Meaning | Format |
| --- | --- | --- |
| Schema Version | Schema used for this document | `1.0.0` |
| Extraction Date | Date of extraction | `YYYY-MM-DD` |
| Source Directory | Directory of the primary source images | Path |
| Source Images | Image filenames used | Semicolon-separated |
| Number of Source Images | Count of images used for this product | Integer |
| Detected Languages | Languages found on the labels | Semicolon-separated |
| Product Identification Confidence | Confidence in product identity | `High`, `Medium`, or `Low` |
| Extraction Confidence | Confidence in the extracted values | `High`, `Medium`, or `Low` |
| Label Coverage | How much of the needed labeling was visible | `Complete`, `Partial`, or `Low` |
| Unreadable Information | Facts that appear present but cannot be read | Short list or `None` |
| Missing Critical Information | Core facts that could not be extracted | Short list or `None` |
| Conflicting Information | Conflicts found | Short list or `None` |
| Manual Review Required | Whether a person should review the document | `Yes` or `No` |
| Manual Review Reasons | Why review is required | Short list or `None` |
| Additional Images Recommended | Surfaces that should be photographed | Short list or `None` |

Use qualitative confidence only. Do not generate numerical confidence percentages.

## 7.25 Source Evidence

Always include this section. Map important facts to source image filenames and label locations when identifiable.

Include evidence for product identification, net quantity, ingredients, allergens, nutrition, storage instructions, dates, batch numbers, product identifiers, prices, uncertain readings, and conflicting information.

Example:

- Product Identification: front.jpg, front label
- Net Quantity: front.jpg, lower front label
- Ingredients: back.jpg, ingredient declaration
