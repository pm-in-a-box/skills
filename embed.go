// Package pminaboxskills exposes the bundled skill library as an embedded
// filesystem. It is consumed by the pminabox runtime at build time — the
// runtime parses each `skills/**/SKILL.md` as an agentskills.io-compatible
// skill and surfaces them to the LLM via the skillspack library.
//
// See https://agentskills.io for the SKILL.md format.
package pminaboxskills

import "embed"

//go:embed all:skills
var Skills embed.FS
