# hospitality-skills

Reusable AI agent skills for everyday hospitality operations.

Each skill works independently, follows the open [Agent Skills](https://agentskills.io) standard, and writes human-readable files you can review, edit, and reuse.

## Hospitality skills

| Skill | Description |
| --- | --- |
| [collect-house](skills/collect-house/) | Collect or update a restaurant house profile, including identity, contact details, and opening hours. |
| [extract-product-information](skills/extract-product-information/) | Extract ingredients, allergens, nutrition, and other product facts from packaging photos. |
| [food-event-finder](skills/food-event-finder/) | Find upcoming food-vendor and catering opportunities and save each event as its own Markdown file. |

## Quick start

Keep business files in the hospitality working folder, separate from this catalog.

1. Clone or download the repository.

```bash
git clone https://github.com/daniel-dihardja/hospitality-skills.git
```

2. Copy the complete directory of the desired skill into the project skill directory used by your agent, for example `skills/collect-house/` → `.agents/skills/collect-house/`.
3. Open the hospitality working folder and request the task.

## Supported agents

| Agent | Project skill directory | Invocation |
| --- | --- | --- |
| Codex | `.agents/skills/` | `$<skill-name>`, or `/skills` |
| Claude Code | `.claude/skills/` | `/<skill-name>` |
| Grok Build Agents Window | `.agents/skills/` | `/<skill-name>` |
| Grok Build Terminal UI | `.grok/skills/` | `/<skill-name>` |

You can also describe the task in natural language.

## Examples

> Collect our restaurant information from our website and prepare a house profile for review.

> Update our Sunday opening hours to 12:00–22:00 and preserve all other restaurant information.

> Extract product information from the packaging photos in the Products folder and flag unreadable information.

> Find food truck opportunities in Berlin for Summer 2027 using the business profile in ./business-profile.md.

## Security and privacy

- Review skill instructions before installation and grant only the permissions needed for the task.
- Data processing depends on the selected AI provider and configuration.
- Verify generated information before operational use, particularly allergens and food-safety details.

## Skill development

| Skill | Description |
| --- | --- |
| [document-skill](skills/document-skill/) | Create, update, or review a human-readable README for an existing skill. |
| [skill-design-guide](skills/skill-design-guide/) | Guide the design, review, and improvement of reusable agent skills. |

## Contributing

Contributions should follow the established skill conventions. Use [skill-design-guide](skills/skill-design-guide/) when designing or reviewing a skill, and [document-skill](skills/document-skill/) when writing or updating skill documentation.
