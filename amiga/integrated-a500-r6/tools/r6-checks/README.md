# R6 checks

These are local review tools. The three experiments start independently from the unchanged Trial 01 checked project. No production transfer. Nothing runs on installation.

Open [the regulator report](../../trials/rp-regulator-01/README.md) and its complete candidate first. Use the result included there without running anything. The older [input supply and USB naming notes](INPUT-AND-USB.md) cover separate copies and have not been merged. The USB alias helper changes copied file text. Do not run it as a design update or use its copied files as the new baseline. Use native schematic and board tools for any permanent net rename.

## Optional reproduction from the hardware repository root

Requires KiCad 10.0.8, its matching Python pcbnew bindings, and standard KiCad libraries. Source the existing workspace environment if needed. No Kelvin or AI required for the regulator check. The tool refuses any other input PCB hash. Generated folders have unique names. The default example keeps scratch work outside the repository.

```bash
r6=amiga/integrated-a500-r6
src="$r6/trials/01-long-20261227T170611Z-saboxuhu/checked-project"
/usr/bin/python3 "$r6/tools/r6-checks/check_regulator.py" "$src" --out "${TMPDIR:-/tmp}/fujinet-r6"
```

A successful run produces regulator-check.json and a refilled candidate. KiCad creates fresh copper item UUIDs, so a rebuilt PCB can have a different file hash. Review the geometric and electrical checks. Preserve the included board and original trial. Do not rerun placement or whole-board routing.

The optional ordinary routing stage in r6.py remains untested with Kelvin. It is unrelated to this result. Follow the repository's authorisation and review process before any further routing.
