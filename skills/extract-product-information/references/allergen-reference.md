# Allergen reference

Schema version: `1.0.0`.

Use this file when extracting allergen information for food and beverage products. For non-food products, mark the allergen section `Not applicable` unless the label itself makes food-allergen or food-contact claims.

An automatically extracted allergen profile is never a guarantee of food safety.

## Default checklist

For restaurant use, always evaluate the EU 14 major allergen categories on food products:

1. Cereals Containing Gluten
2. Crustaceans
3. Eggs
4. Fish
5. Peanuts
6. Soybeans
7. Milk
8. Nuts
9. Celery
10. Mustard
11. Sesame
12. Sulphur Dioxide and Sulphites
13. Lupin
14. Molluscs

If the user names another jurisdiction, also evaluate the allergen categories required there. Record extra categories under Additional Allergens and as their own fields when needed.

Preserve specific cereal and nut varieties when the label names them, such as wheat, barley, rye, oats, spelt, almond, hazelnut, walnut, cashew, pecan, Brazil nut, pistachio, or macadamia.

## Status vocabulary

Each of the 14 category fields must use exactly one of these statuses:

- `Contains`
- `May contain`
- `Declared free from`
- `Not declared`
- `Unknown`
- `Conflicting information`

Do not use `Not visible`, `Unreadable`, or `Not applicable` as the status of a food allergen category. Map those situations as follows:

- Relevant allergen or ingredient area not shown: `Unknown`
- Allergen or ingredient text appears but cannot be read: `Unknown`
- Label area visible and readable, and that allergen is not stated: `Not declared`
- Non-food product with no allergen relevance: omit the 14 category fields and record the allergen section as not applicable in Extraction Metadata or a short Allergens section

## Evidence types

Distinguish these evidence types. Record the original wording.

| Evidence | Meaning | Typical status |
| --- | --- | --- |
| Explicit declaration | The label names the allergen as present, often in bold, capitals, or an allergen statement | `Contains` |
| Ingredient evidence | A listed ingredient is that allergen or a known derivative named on the label | `Contains` |
| Precautionary statement | "May contain", "produced in a factory that also processes", or equivalent | `May contain` |
| Manufacturer free-from claim | The label explicitly claims the product is free from that allergen | `Declared free from` |
| Missing information | The relevant area is not shown or cannot be read | `Unknown` |
| No statement | The relevant area is visible and the allergen is not mentioned | `Not declared` |

`Contains` may be used when the allergen is explicitly declared or when a listed ingredient establishes it. In Source Evidence or Allergen Evidence, say which of those two applied.

Never treat a missing declaration as proof that an allergen is absent.

Never convert `May contain` into `Contains`.

Never convert `May contain` into `Declared free from`.

Never infer `Declared free from` from a missing ingredient, a dietary logo that is not an allergen claim, or general product knowledge.

## Field rules

- Explicit Allergen Declaration: original wording of the contains statement, or `Not declared` / `Unknown`.
- Precautionary Allergen Declaration: original wording of may-contain or cross-contact statements, or `Not declared` / `Unknown`.
- Cross-contamination Warning: original wording when distinct from the precautionary declaration.
- Allergen-Free Claims: original free-from wording. Do not invent claims.
- Allergen Evidence: short mapping from each `Contains`, `May contain`, or `Declared free from` status to the label wording or ingredient that supports it.
- Allergen Label Completeness: `Complete` when the ingredient declaration and allergen-relevant panels needed for the 14 categories are visible and readable; otherwise `Partial` or `Unknown`.
- Allergen Review Required: `Yes` or `No`.

Set Allergen Review Required to `Yes` when any of these is true:

- Any category is `Unknown` or `Conflicting information`
- The ingredient declaration or allergen panel is incomplete, unreadable, or not visible
- A free-from claim conflicts with ingredients or another declaration
- Precautionary wording is ambiguous
- Multilingual allergen statements disagree
- The product is food and allergen completeness is not `Complete`

## Conflicts

If a free-from claim conflicts with ingredient information or another allergen statement:

1. Keep the free-from claim.
2. Keep the conflicting ingredient or declaration.
3. Set the affected category to `Conflicting information`.
4. Set Allergen Review Required to `Yes`.
5. Record both pieces of evidence.

If one language declares an allergen and another language omits it, treat that as conflicting or incomplete information. Do not pick the more convenient language.

## Incomplete or ambiguous labels

If the label is incomplete or ambiguous, mark every affected category `Unknown` and flag the document for review.

If only the front of the pack is available and the ingredient list is not visible, every food allergen category is `Unknown`.

If the ingredient list is complete and readable, categories that are neither declared, evidenced by ingredients, covered by a precautionary statement, nor claimed free-from are `Not declared`. `Not declared` is not a free-from finding.

## Sulphites, gluten cereals, and nuts

- Sulphur dioxide and sulphites: use `Contains` when the label declares sulphites or names a sulphite additive at a level the label itself treats as an allergen declaration. If the label only lists a sulphite additive and the allergen status is unclear, record the additive in Food Additives and set the allergen status from the allergen wording. If that cannot be determined, use `Unknown` and flag review.
- Cereals containing gluten: if the label names wheat, barley, rye, oats, spelt, or kamut, preserve the cereal name in Allergen Evidence and set Cereals Containing Gluten to `Contains` unless the label explicitly states that the cereal has been processed to remove gluten and makes a corresponding claim. If that claim exists, record the claim and flag review rather than silently choosing a status.
- Nuts: tree-nut declarations stay under Nuts, with the named nuts preserved. Peanuts stay under Peanuts.

## What this skill must not do

- Do not give kitchen, guest, or medical advice from the extracted profile.
- Do not state that a dish made with the product is safe for an allergic guest.
- Do not treat lactose-free as milk-free.
- Do not treat gluten-free as wheat-free unless the label says so.
- Do not treat vegan as allergen-free.
