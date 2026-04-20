.PHONY: list validate build

list:
	@find skills -name SKILL.md | sort

validate:
	@echo "validate: run the agentskills.io reference validator once available"
	@echo "  https://github.com/agentskills/agentskills/tree/main/skills-ref"
	@echo "stub for now — just confirm each SKILL.md starts with YAML frontmatter"
	@find skills -name SKILL.md | xargs -I{} sh -c 'head -1 "{}" | grep -q "^---$$" || { echo "{} missing frontmatter"; exit 1; }'
	@echo "ok"

build:
	go build ./...
