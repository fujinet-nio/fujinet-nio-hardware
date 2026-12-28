# ER17 · R6 development handover

**Open [integrated-a500-r6.kicad_pro](../../development/integrated-a500-r6.kicad_pro) for further engineering.** Keep the project in the hardware repository. The shared J40 symbol lives in the repository's kicad/libraries directory. [Findings and closure tests](../../FINDINGS.md) govern release. Do not order, plug into an Amiga or produce manufacturing files from this checkpoint.

![Outer copper layers, both viewed from the front](R6-ER17.png)

## Decision

Promote the [ER15 J1 trial](../er-15/README.md) to a named development project. It carries the SD pull-ups, provisional R102/R103 and C117 changes, held supervisors and modified J1 ground lands. The comparison project with stock J1 still has the four known clearance findings. Keep both trials for comparison. The older board at the R6 root, ER11 and R5 remain untouched. Final manufacturing promotion is withheld. No production files are included.

Source commit 816f7319897880229f424e1b6efafd9243c5f78f. Handover based on 48fda1b7435a9bc44957114ba1e7c4a4b19bc8a9. All 25 source project files matched the first commit. The ER16 BOM and two review documents matched the second. Changes in the development copy are the R6 project basename, project references, relative symbol path and schematic title metadata including the development warning. The local KiCad preferences file is omitted. PCB and rule files remain byte-identical. Any inherited internal object names remain intact.

## Native regression

| KiCad 10.0.8 | ER15 source | R6 development |
|---|---|---|
| Saved zones · DRC / opens / parity | [0 / 0 / 0](source-saved.json) | [0 / 0 / 0](development-saved.json) |
| Refilled zones · DRC / opens / parity | [0 / 0 / 0](source-refill.json) | [0 / 0 / 0](development-refill.json) |
| ERC | [31](source-erc.json) | [31](development-erc.json) |
| Components, library parts and nets | 288 nets, 1,033 endpoints | Identical exported XML sections |
| Schematic BOM | 210 rows | [Identical to ER15 and ER16](development.csv) |

All enabled severities and all track errors checked. The same five DRC and four ERC ignored categories remain visible in the JSON reports. Each ERC item matches the saved ER15 sheet UUID path, issue details and [pin disposition](../er-15/erc-dispositions.csv). Thirty external inputs depend on the Amiga. The other finding is U9 ST tied to ground. No exclusions added. A clean layout check cannot establish supply margin, timing, assembly yield or safe operation.

## What happens next

1. **Power first.** Resolve P01 and P02 on the development copy. Demonstrate a defensible input range and protection margin including transients. Check C117 against the regulator output network, feedback and transient requirements. Keep H01 open pending manufacturer evidence on U60/U90/U91. Do not fit an unconfirmed suffix.
2. **Host and physical checks.** Resolve H02 bus timing and off-state safety. Account for P03, U01 and R01. Confirm J1 tail overlap, paste and hole registration with the assembler under M01. Close the mechanical and sourcing items M02 and C02, including the actual 86-way socket.
3. **Complete professional assembly only.** Require all selected SMT and through-hole parts, switches, headers, J1 shield stakes and both sides of J40 fitted and inspected by the supplier or their assembly partner. Confirm all 86 contacts and orientation. Fit one LED option per channel. Supply J60 open. No soldering by the owner. ER16 local finishing assumptions are superseded. Price does not drive design changes.
4. Repeat regression on any revised design with an explicit change record. Require a separate manufacturing release decision. Isolated bring-up B01–B04 follows assembly before any connection to the Amiga.

## Reproduce this exact checkpoint

From the hardware repository root with Python 3 and KiCad CLI 10.0.8 and its standard libraries installed, run the following in Bash.

```bash
out=$(mktemp -d)
python3 amiga/integrated-a500-r6/tools/r6-checks/er17.py "$out"
```

The [checker](../../tools/r6-checks/er17.py) uses temporary project copies and compares with [pinned hashes](verified.json). It intentionally fails on changed design inputs. Open the actual project path in KiCad since a directory shortcut can break relative symbol resolution. The exported BOM is verification evidence only and includes mutually exclusive alternatives.
