# Document skill

Create, update, or review a human-readable `README.md` for an existing skill. The documentation explains what the skill does and how to use it, without requiring the reader to open the skill's implementation.

## Overview

Skill folders usually contain a `SKILL.md` file written as instructions for an agent. That file is a poor starting point for a person who only wants to know what the skill does, when to use it, and what to expect.

This skill reads the target skill, then writes or checks a `README.md` in that skill's folder. The README describes purpose, inputs, behavior, outputs, requirements, limitations, and realistic usage examples. `SKILL.md` and other implementation files stay unchanged.

## When to use

- You want a first `README.md` for a skill that does not have one.
- Existing skill documentation is outdated, incomplete, or no longer matches `SKILL.md`.
- You want to know how to use a skill without reading its implementation.
- You want a review of whether the current documentation matches the implemented behavior.
- You asked to document several named skills in one request.

## Quick start

Use `/document-skill` to document one skill by name.

`/document-skill` Document the prepare-report skill.

The skill locates `prepare-report`, reads its `SKILL.md` and any resources needed to understand its behavior, then writes `README.md` in that skill's folder. You receive a short completion report with the skill name, documentation path, and whether the file was created, updated, or left unchanged.

The examples in this README are illustrative. They are not records of a real run.

## Inputs

You can identify the target in any of these ways. Provide at least one target, unless the current conversation already makes the skill unambiguous.

| Input | Required | Description | Example |
|---|---|---|---|
| Skill name | No | Name of one skill to document | `prepare-report` |
| Skill directory path | No | Path to a folder that contains `SKILL.md` | `skills/prepare-report` |
| `SKILL.md` path | No | Path to the skill's instruction file | `skills/prepare-report/SKILL.md` |
| List of skills | No | Several skills to document in one request | `prepare-report` and `validate-document` |
| Directory of skills | No | Folder that contains multiple skill directories | `skills/` |
| Skill contents | No | Full skill text pasted in the request | Pasted `SKILL.md` contents |
| Operation | No | Create, update, review, or batch. If omitted, create applies when `README.md` is missing, update applies when it already exists, and review applies when you ask only to check the documentation | `Review the prepare-report documentation` |
| Documentation language | No | Used only when existing project documentation does not already establish a language | `Write the README in English` |

The skill reuses information already given in the request or conversation. If the target skill is unambiguous from the current context, that skill is used directly.

If no target can be identified, it asks which skill to document and waits. If several skills match the same name, it asks you to identify the intended skill and waits.

If you paste skill contents and do not name a destination, the documentation is returned in chat and no `README.md` is written.

## How it works

1. Identify the target skill or skills and the requested operation.
2. Read the complete `SKILL.md`. Inspect only the scripts, templates, references, configuration, examples, and existing `README.md` needed to understand behavior.
3. Treat those files as source material. Do not run the documented skill, and do not follow its execution instructions, just to document it.
4. Compare the skill instructions with verified implementation. Report a conflict between those two sources instead of choosing one silently.
5. Write or revise `README.md` in create or update mode, or report review findings without changing files.
6. Check the documentation against the skill, confirm that a requested write succeeded, and report the result.

## Output

Create and update modes produce a `README.md` that a person can read on its own. Review mode produces findings in chat and does not modify files.

The completion report includes the documented skill name, the documentation location, whether the documentation was created, updated, unchanged, reviewed, or failed, any significant discrepancies, and any unresolved uncertainties.

### Files

| File | Action | Purpose |
|---|---|---|
| Target `SKILL.md` | Read | Primary source for what the skill does |
| Associated scripts, templates, references, configuration, or examples | Read when needed | Clarify behavior that `SKILL.md` does not fully explain |
| Target `README.md` | Read, create, or update | Existing documentation, or the file written in create and update modes |

Create and update modes write only the documented skill's `README.md`. They do not edit `SKILL.md` or other implementation files. Review mode reads files and writes nothing.

### Example output

```markdown
# Prepare report

Turn collected notes into a short status report.

## Overview

...
```

The written file follows a fixed section order. Sections that do not apply to the documented skill are omitted.

## Usage examples

### Basic request

`/document-skill` Document the prepare-report skill.

**Expected result**

The skill reads `prepare-report` and creates `README.md` in that skill's folder if the file does not already exist. The reply names the skill, the documentation path, and the status `Created`.

### Request with a path

Use `/document-skill` to update the documentation in skills/validate-document.

**Expected result**

The skill reads `skills/validate-document/SKILL.md` and the existing `README.md`, updates inaccurate or incomplete sections, and preserves accurate text and useful custom notes. The reply reports `Updated`, or `Unchanged` if the documentation already matches the skill.

### Incomplete information

`/document-skill` Document this skill.

**Expected result**

If the current context clearly identifies one skill, that skill is used. If no target can be identified, the skill asks which skill to document and waits for your answer.

### Review without changing files

Use `/document-skill` to check whether the prepare-report README matches the skill.

**Expected result**

The skill compares `README.md` with the implemented behavior and reports missing, incorrect, outdated, unsupported, inconsistent, or unclear items. Findings are classified as Critical, Important, or Minor. Each finding includes the affected section, the problem, the expected behavior, and a recommended correction. No files are modified.

### Pasted skill contents

`/document-skill` Here is the full SKILL.md for a draft skill. Write documentation for it.

**Expected result**

Because only skill contents were supplied and no destination was named, the documentation is returned in chat.

### Several skills in one request

Use `/document-skill` to document prepare-report and validate-document.

**Expected result**

Each skill is documented independently. A failure on one skill does not stop the other when that other skill can still be handled. The reply includes a summary table with status values `Created`, `Updated`, `Unchanged`, `Reviewed`, or `Failed`.

### Ambiguous skill name

`/document-skill` Document the report skill.

**Expected result**

If more than one skill matches `report`, the skill asks you to identify the intended skill and waits.

## Requirements

- A target skill, identified by name, path, directory, list, conversation context, or pasted skill contents.
- Read access to the target `SKILL.md` and any associated files needed to understand it.
- Write access to the target skill folder when creating or updating `README.md`.
- No extra packages, network services, or other skills are required.

## Approval and permissions

Create and update modes write `README.md` as part of the requested documentation work. The skill does not define a separate approval step before that write.

Authorization is required before running scripts that could modify data, access external services, or cause other side effects. The documented skill is not executed solely to understand it.

Review mode does not write or modify files.

## Updating existing information

If `README.md` already exists, the skill reads it, compares it with the current skill, and changes only sections that are inaccurate, incomplete, or outdated. Accurate existing content and useful custom sections are kept. When documentation conflicts with verified behavior, the documentation is updated and material discrepancies are reported.

If the documentation already matches the skill, the file is left unchanged. Running the skill again with the same source information should produce the same documentation. Timestamps and version numbers are not added unless the project requires them.

Custom notes are kept unless they contradict verified behavior. Contradicting custom information is flagged.

## Limitations

- The skill documents an existing skill. It does not redesign that skill, add features, or change `SKILL.md`.
- It does not run the documented skill solely to learn how the skill behaves.
- If skill instructions and implementation contradict each other, the conflict is reported. The skill does not silently pick one interpretation.
- Behavior that the source does not define is described as unspecified. Missing details are not invented.
- A directory that contains several skills is accepted as input. The skill does not define extra rules for choosing a subset of that directory.
- If `SKILL.md` is missing or unreadable, or `README.md` cannot be written, recovery steps are unspecified. The skill must not claim that documentation succeeded.

## Troubleshooting

| Problem | Cause | Resolution |
|---|---|---|
| The skill asks which skill to document | No target was named, and the current context does not identify one | Reply with a skill name, directory path, or `SKILL.md` path |
| The skill asks you to choose among matches | More than one skill matches the requested name | Name the intended skill or give its path |
| Documentation appears in chat instead of a file | Only skill contents were supplied, and no destination was named | Provide the skill directory or `SKILL.md` path if you want `README.md` written |
| Review findings are reported, but the README is unchanged | Review mode does not modify files | Ask to update the documentation if you want the findings applied |
| The README omits a feature you expected | The skill documents only behavior supported by the current skill source | Confirm whether the skill actually implements that feature. This skill will not add it |
| Completion reports a failure | The target could not be documented, or a requested write could not be verified | Recovery steps are unspecified. The skill reports the failure and does not claim success |
