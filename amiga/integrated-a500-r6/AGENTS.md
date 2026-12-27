# R6 working instructions
Read this file, STATUS.md, PLAN.md, DECISIONS.md, then only evidence needed for the next action. Governing scope: ../docs/R6-BRIEF.md. Parent hardware AGENTS.md still applies.

R6 is a separate electrical-baseline copy. R5 and its candidates are read-only. The `integrated-a500-r5` basename is deliberately retained inside R6 to preserve schematic instance/project associations; folder identifies R6. Do not initialise again.

Only J40 is fixed. Preserve electrical identities, footprint associations, outline and J40 geometry. Other placement is provisional. No electrical remapping without separate approval. Four layers, ordinary through vias, no drill in pasted pads, continuous reference planes. Preserve datasheet constraints, not old corridors.

Use existing MCP/native KiCad/Kelvin tools; no new router infrastructure. PCB API scripts are allowed for repetitive geometry/validation. Never edit CAD S-expressions manually. One initial trial and at most one revised-placement trial, only for measured congestion. Trial copper stays in trials/, never overwrites the unrouted placement.

Before long runs record input, command, output and completion check in STATUS.md. Commit meaningful checkpoints and all six handover files. Never push or update workspace submodule pins. Stop at Milestone 1 review; no production routing/fabrication. Prototype £100 ceiling is unverified until a later quote.

Current review boundary: the owner-run extended Trial 01 is complete and reviewed. Read STATUS.md and its linked review. Experimental copper is committed separately; root R6 remains unrouted. Do not rerun the long script, route, move parts or transfer copper without the next approval.
