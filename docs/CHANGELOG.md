# Change log

What changed in the engine and dashboard, why, and how it was checked. Newest
first. Open items and ideas live in `docs/FUTURE_UPDATES.md`; HOMER agreement is
in `docs/VALIDATION.md`.

---

## 1 December 2026 — Clean-up of settings that did nothing

**Purpose:** remove or hide inputs that appeared on the Components page but had no
effect on any calculation, so users are not misled. Each one was confirmed unused
by reading the code and, where relevant, by changing it on a copy of Dhule and
checking that results stayed identical.

**Effect on results: none.** Dhule (HOMER comparison design: 4,000 kW PV,
1 turbine, 6 battery strings, 1,500 kW converter) is unchanged after every step:

| Quantity | Value |
|---|---:|
| PV production | 5,716,991 kWh/yr |
| Wind production | 2,077,677 kWh/yr |
| Battery discharge | 1,576,603 kWh/yr |
| Grid purchases / sales | 2,128,054 / 507,577 kWh/yr |
| Total NPC | ₹793,047,881 |

Tests: 274 passed; the same 4 known failures as before (listed in
`docs/VALIDATION.md` / `docs/FUTURE_UPDATES.md`).

### Hidden (code kept, can be switched back on)

Switches are in `dashboard/ui/feature_flags.py`. Set to `True` and restart the
dashboard to show the option again.

| Item | Switch | While hidden |
|---|---|---|
| PV **MPPT Settings** box (7 fields) | `SHOW_PV_MPPT_UI = False` | Saving writes the MPPT defaults (MPPT off). |
| PV **Tracking System**: single-axis and dual-axis options | `SHOW_PV_TRACKING_OPTIONS = False` | Only `no_tracking` is offered and saved. Projects saved earlier with tracking load as fixed — which is what they already calculated. |

Files: `dashboard/ui/feature_flags.py`, `dashboard/ui/components/pv_panel.py`,
`dashboard/ui/components_state.py`.

### Removed

| Item | Why it was removed | Replacement / note |
|---|---|---|
| PV **clearness-index cap** (`use_clearness_index_cap`, `kt_max` = 0.82) | A workaround from before PV matched HOMER. The real causes were found and fixed (day numbering, equation of time, cell temperature, kT > 1 handling — `docs/VALIDATION.md` items 1–4). Off in every project; turning it on moved results away from HOMER; it silently did nothing on projects without clearness columns. | HOMER's rule (kT > 1 → 0.75) is always applied. The clearness display on the Resources page is kept as a weather-data check. |
| Wind **Maintenance** tick box | A single on/off flag with no schedule or calculation behind it. | Downtime → *Availability Losses %*; routine cost → *O&M Cost per Turbine*. Future idea: one-off costs in chosen years (`FUTURE_UPDATES.md` 6.4). |
| Battery **String Size** | Never used — capacity, voltage and currents are entered per string. Changing 1 → 4 gave identical results; a user could expect 4× capacity. Also removed from the battery table on the Results page. | — |
| Converter **Parallel with AC Generator** | The model has no generator component, so it could never apply. | Re-add only if a generator component is built. |
| `scripts/diag_kt_cap.py`, `scripts/diag_kt_max.py`, `scripts/diag_search_space_kt.py` | Diagnostics for the removed cap. | Still available on the `validation-archive` branch. |

**Old project files still open.** `core/components/config.py` ignores the removed
keys when loading (`REMOVED_PV_ORIENTATION_KEYS`, `REMOVED_WIND_KEYS`,
`REMOVED_BATTERY_KEYS`, `REMOVED_CONVERTER_KEYS`); tests in
`tests/test_components_config.py` cover each one. The keys were also deleted from
the five project files in `projects/`. A project saved on the server before this
update keeps working; the keys disappear the next time it is saved.

Files: `core/components/{pv,wind,battery,converter,config}.py`,
`core/simulation/pv_model.py`, `core/resources.py` (docstring),
`dashboard/ui/components/{pv,wind,battery,converter}_panel.py`,
`dashboard/ui/components_state.py`, `dashboard/pages/06_Results.py`, tests,
`projects/*/components.json`.

### Left as is, by decision

- PV **Orientation** settings (including the *Enable Orientation Model* box) and the
  PV/Wind **Bus (AC/DC)** settings — to be improved later (`FUTURE_UPDATES.md`
  3.5a, 3.5b).
- Grid **Enable Net Metering** and **CO₂ Emissions** — visible but not yet modelled
  (`FUTURE_UPDATES.md` 6.5, 6.6).

### Checked and confirmed working

- **Wind turbine losses** (all 7): entered on the Wind page, saved, reloaded, and
  applied in the simulation and NPC. Losses combine multiplicatively (5% + 10% →
  ×0.855 exactly); each box alone at 10% → ×0.900. On Dhule, 5% availability + 10%
  wake losses gave −14.5% wind energy and +4.46% NPC. (The hidden `losses.enabled`
  flag in the file has no effect; there is no dashboard control for it.)
- **Wind temperature density correction**: with it on, Dhule wind matches HOMER
  (2,077,677 vs 2,077,749 kWh); off, +4.4%. The altitude part is not modelled yet
  (`FUTURE_UPDATES.md` 4.3).

### Findings recorded for later (no code change)

- The averaged weather year lowers Dhule wind energy by **20.3%** compared with the
  real hourly years (Karnataka −1.2%) — `FUTURE_UPDATES.md` 5.3, high priority.
- Full lists of what works and what does not for PV, wind, battery, converter and
  grid are in `FUTURE_UPDATES.md`.

### Documentation

- `docs/FUTURE_UPDATES.md` created (30 November) and kept up to date.
- `docs/VALIDATION.md` item 4 and `docs/PRESENTATION_MASTER_BLUEPRINT.md` (sections
  6.5 and the converter notes) updated for the removals.
- `docs/BESS_TECHNICAL_VERIFICATION.md` → revision 1.1 (string size and generator
  option removed from the field tables, validator text and section 15.2).
  `docs/CALCULATION_REFERENCE.md` → revision 1.1 (formula PV-01, the clearness cap,
  marked retired). `docs/BESS_VERIFICATION_EVIDENCE.md` and
  `docs/CALCULATION_EVIDENCE.md` are dated snapshots: their old values are kept,
  with a note that those settings were later removed.
- The Word versions (`docs/BESS_Technical_Verification.docx`,
  `docs/Hybrid_Engine_Calculation_Reference.docx`) were rebuilt with
  `scripts/build_bess_document.ps1` / `scripts/build_calculation_document.ps1`, which
  also regenerate the two evidence files from the current code and projects. The
  scripts were fixed first: they had the dates 22/26 October 2026, the header
  "REV 1.0" and an outdated "Python could not start / no tests were run" sentence
  hard-coded. They now use the generation date and read the revision from the
  document. Re-run both scripts after future changes to keep the Word files current.
