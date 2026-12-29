# hospitality-skills

Standalone Agent Skills for hospitality office work. Each skill is a folder with a `SKILL.md` file. The same skills can run in Codex, Claude Code, Grok Build, and other tools that support the [Agent Skills](https://agentskills.io) format.

This repository is the catalog. Run the skills in a hospitality working folder, not in this repo.

## Layout

```text
hospitality-skills/
├── README.md
└── skills/
    └── collect-house/
        └── SKILL.md
```

Keep one skill per folder. The folder name matches the skill `name`. Add `scripts/`, `references/`, or `assets/` only when a skill needs them.

Use portable frontmatter only:

```markdown
---
name: collect-house
description: What this skill does and when to use it.
---
```

## Skills

| Skill | Job |
| --- | --- |
| [collect-house](skills/collect-house/) | Collect foundational restaurant facts into `House/House.md`. |
| [extract-product-information](skills/extract-product-information/) | Extract product facts from packaging images into Markdown files. |

## Install into a working folder

From the hospitality folder that holds the business files:

```bash
npx skills add <owner>/hospitality-skills -a codex -a claude-code -a grok -a cursor
```

That installs into the folders each tool reads:

| Tool | Project folder |
| --- | --- |
| Codex | `.agents/skills/` |
| Claude Code | `.claude/skills/` |
| Grok Build Agents Window | `.agents/skills/` |
| Grok Build Terminal UI | `.grok/skills/` or `.agents/skills/` |

You can also copy or symlink one skill:

```bash
mkdir -p .agents/skills .claude/skills
cp -R /path/to/hospitality-skills/skills/collect-house .agents/skills/
ln -s ../../.agents/skills/collect-house .claude/skills/collect-house
```

Open the working folder in the agent. Invoke a skill as `/collect-house` with your request, or ask for the job in plain language.
