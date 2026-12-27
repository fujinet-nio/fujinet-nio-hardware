# R6 status
Milestone 1: clean project initialisation; placement/trial not yet performed.

Candidate: integrated-a500-r5.kicad_pcb (unrouted). Source: authoritative R5 at f0fc521d; source hash and removed layout constraints: evidence/source.json. Initial commit is the commit containing this status. R5 untouched.

214 footprint identities retained. Removed 53 inherited groups and obsolete zones; only J40 locked. Connector clearance and antenna exclusion retained. Four-layer stackup copied from the verified R5 routing foundation; ground planes recreated. All other current positions are inherited placeholders, not R6 approvals.

Clean validation: 499 unconnected joins, zero schematic parity findings, identical footprint UUIDs/associations/pad nets and J40 geometry. DRC retains 4 J1 hole findings, U30 library mismatch and 199 reference text-height findings under the inherited fabrication rules. No copper is present. ERC report is evidence/clean-erc.json.

Next action: calculate J40→buffer→U20 pin ordering and place the complete board for the first trial. No trial has run. Cost, access, electrical layout and routing quality are not qualified.
