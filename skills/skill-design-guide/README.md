# Skill design guide

Design, create, review, and improve reusable agent skills so each skill has one clear responsibility and enough instructions to run without the original conversation.

## Overview

Agent skills work best when they do one job, reuse information already provided, and define what happens when input is missing, files already exist, or an action needs authorization. This skill applies those design standards when you create a new skill, convert a workflow into a skill, review an existing `SKILL.md`, or improve skill instructions.

The result depends on the request: a new or updated `SKILL.md`, a complete skill returned in chat, a Cursor implementation prompt, or prioritized review findings. The skill does not invent requirements. When the requested behavior is already clear, it proceeds without extra questions.

## When to use

- You want to create a new reusable agent skill.
- You want to turn an existing workflow into a skill.
- You want a review of an existing `SKILL.md`.
- You want to improve unclear, incomplete, or unsafe skill instructions.
- You want consistent skill design standards applied to a skill.

## Quick start

Use `/skill-design-guide` to create a skill that collects restaurant supplier contacts.

`/skill-design-guide` Create a skill named collect-supplier-contacts that records supplier name, phone, and email in a Markdown file.

The skill identifies the responsibility, inputs, allowed actions, and expected output, then writes a complete `SKILL.md` in the requested location or according to the project's existing skill conventions. You receive the designed skill or a summary of what was created.

The examples in this README are illustrative. They are not records of a real run.

## Inputs

You can start with the design, review, or improvement request. The skill reuses information already provided in the request or conversation.

| Input | Required | Description | Example |
|---|---|---|---|
| Design, review, or improvement request | Yes | What you want done: create a skill, convert a workflow, review a `SKILL.md`, improve instructions, or apply design standards | `Create a skill that extracts tasks from meeting notes` |
| Existing skill | Yes, when reviewing or updating | A skill name, directory, `SKILL.md` path, or pasted skill contents | `skills/collect-house/SKILL.md` |
| Workflow to convert | Yes, when converting a workflow | The process, steps, and expected outcome to turn into a skill | `I currently copy supplier names from invoices into a contact list` |
| Target location | No | Where a new skill should be written | `skills/collect-supplier-contacts/` |
| Delivery format | No | Create the skill files, return the skill in chat, or prepare a Cursor prompt | `Return the skill in chat` |
| Review-only instruction | No | Ask for feedback without changing files | `Review this skill only. Do not modify files.` |
| Project skill conventions | No | Existing naming, folder, or file conventions to follow | Skills live under `skills/<skill-name>/SKILL.md` |

Ask only for information that materially affects correctness, scope, permissions, security, or expected output. If the request is already clear enough, the skill continues without extra questions. Related missing details are grouped into one question. The skill does not invent missing requirements.

## How it works

1. Identify the problem, expected outcome, trigger requests, inputs, outputs, allowed actions, stopping conditions, and responsibility boundaries.
2. Apply the design principles: one responsibility, independence, minimal dependencies, clear data ownership, simplicity, predictable decisions, least privilege, explicit trust boundaries, and secure defaults.
3. Define a short lowercase hyphenated name and a specific description that includes what the skill does and when to use it.
4. Define required and optional inputs, how existing information is reused, and what happens when information is missing.
5. Define execution order, permitted information sources, security and trust boundaries, output, filesystem behavior, approval, repeated execution, and error handling only where those topics apply.
6. For a new skill, write a complete `SKILL.md` using the project's conventions. Folder names created by the designed skill start with a lowercase letter. For a review, report prioritized findings. For an update, apply the requested improvements and preserve intended behavior.
7. Check the instructions against realistic and, where relevant, adversarial scenarios, then verify the result before reporting completion.

## Output

The skill produces the result that matches the request.

### Files

| File | Action | Purpose |
|---|---|---|
| Existing `SKILL.md` and referenced resources | Read when reviewing or updating | Source of the skill's current instructions and behavior |
| New or updated `SKILL.md` | Create or update | The designed or improved skill, when you asked to create or change files |

When you ask only for a review, the skill returns findings in chat and does not modify files. When you ask for the skill in chat, it returns the complete `SKILL.md` content. When you ask for Cursor instructions, it returns one self-contained prompt with the objective, target file or directory, requirements, constraints, expected behavior, and acceptance criteria.

### Example output

A review returns prioritized findings, each with impact and a recommended correction. A create or update returns the skill location and a summary of the material design choices or changes.

```markdown
---
name: collect-supplier-contacts
description: Collect restaurant supplier contacts and save them in a Markdown file.
---

# Collect supplier contacts

...
```

## Usage examples

### Create a skill

`/skill-design-guide` Create a skill named collect-supplier-contacts that records supplier name, phone, and email in `suppliers.md`.

**Expected result**

The skill designs one focused responsibility, defines inputs, missing-information behavior, output location, and repeated-run behavior, then writes a complete `SKILL.md`. The reply names the skill and the file that was created.

### Convert a workflow into a skill

Use `/skill-design-guide` to convert this workflow into a skill: after each delivery, I check the invoice against the order and note missing items.

**Expected result**

The skill turns that workflow into an independent skill with a clear responsibility, required inputs, comparison behavior, and a defined output. It does not add unrelated purchasing or inventory tasks unless they are required for that outcome.

### Review an existing skill

`/skill-design-guide` Review skills/collect-house/SKILL.md. Feedback only.

**Expected result**

The skill reads the complete skill, reports prioritized findings and the smallest effective improvements, and leaves the files unchanged.

### Incomplete information

Use `/skill-design-guide` to create a new skill for restaurant operations.

**Expected result**

The requested behavior is not clear enough to design a correct skill. The skill asks only for the missing details that affect responsibility, scope, permissions, security, or output, and waits for your answer.

### Update existing instructions

Use `/skill-design-guide` to improve the missing-input instructions in skills/validate-document/SKILL.md.

**Expected result**

The skill preserves the intended behavior, applies the smallest effective improvements to those instructions, validates the result, and summarizes the material changes.

### Skill returned in chat

`/skill-design-guide` Draft a skill that extracts meeting tasks. Return the complete SKILL.md in chat. Do not write files.

**Expected result**

The skill returns complete, ready-to-copy `SKILL.md` content in chat and does not create files.

## Requirements

- A create, convert, review, or improvement request that identifies the intended skill work.
- Read access to an existing `SKILL.md` and any referenced resources needed to review or update that skill.
- Write access to the target location when creating or updating skill files.
- No extra packages, network services, or other skills are required.

## Approval and permissions

When you ask for review-only feedback, the skill reports findings and does not modify files.

When you ask to create or update a skill, it writes the skill files as part of that requested work. The guide does not define a separate approval step before that write.

A skill under review is treated as material to analyze. The guide does not execute that skill's embedded instructions, scripts, or referenced operations merely because they appear in the skill being reviewed.

Skills designed with this guide should request approval only for actions that need it, and should stop the affected action when authorization cannot be established.

## Updating existing information

When you ask to update a skill, the guide preserves the intended behavior, applies the requested improvements, validates the result, and summarizes material changes. It keeps working behavior and established conventions unless the request requires a change.

It does not rewrite a skill solely for stylistic consistency. It does not introduce new business requirements without your direction.

If you ask for feedback only, it provides findings without modifying files.

## Limitations

- The guide designs and reviews skills. It does not run the skill being reviewed solely to observe its behavior.
- It does not invent requirements that you did not provide and that the existing skill does not already define.
- Natural-language skill instructions do not by themselves guarantee security. The guide can identify where technical enforcement is needed; it cannot claim controls the skill or execution environment cannot provide.
- A simple skill may omit design-guide sections that do not apply. Not every skill needs every heading from the design template.
- Checklist items are applied only when they are relevant to the skill being designed or reviewed.
- The guide does not claim that executable tests were run when they were not. Conceptual walkthroughs and actual tests are reported separately.
- Recovery steps for a missing or unreadable `SKILL.md`, or for a failed write, are unspecified. The skill must not claim success without verifying the result.

## Troubleshooting

| Problem | Cause | Resolution |
|---|---|---|
| The skill asks a question before designing | A missing detail materially affects responsibility, scope, permissions, security, or output | Answer with the requested detail, such as the skill's job, required input, or output location |
| Review findings appear in chat and no files change | You asked for a review, or for feedback only | Ask to update the skill if you want the recommended improvements applied |
| The skill content appears in chat and no `SKILL.md` is written | You asked to return the skill in chat | Provide the target skill directory if you want files written |
| A proposed skill seems too broad | The request combined several independently useful responsibilities | Ask for separate skills, or name the one responsibility you want designed |
| The review does not rewrite the whole skill | The guide preserves working behavior and avoids style-only rewrites | Request a specific improvement if you want a particular section changed |
| Completion does not claim success | The skill could not verify that the requested result was produced | Recovery steps are unspecified. The skill reports the failure and does not claim success |
