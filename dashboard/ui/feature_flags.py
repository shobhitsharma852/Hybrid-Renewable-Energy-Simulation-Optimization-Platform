"""
Central on/off switches for optional dashboard UI.

Flip a flag to True to bring a hidden feature back into the UI without
touching or restoring any surrounding code — the implementation underneath
stays exactly as it is either way.
"""

# Per-component "Sizing Mode" radio (Discrete Options vs InSolare Optimizer) on
# the PV / Wind / Battery / Converter panels, plus the "Optimizer mode" radio
# and "Run InSolare Optimizer" button on the Optimization page.
# core/optimization/insolare_optimizer.py stays fully implemented regardless
# of this flag — only its dashboard entry points are gated.
SHOW_INSOLARE_OPTIMIZER_UI = False

# PV "MPPT Settings" box on the Components page. The MPPT fields are stored in
# components.json but are not yet used by the simulation or the NPC, so the box
# is hidden to avoid implying they have an effect. While hidden, saving writes
# the PVMPPTSettings defaults (MPPT off). core/components/pv.py keeps the full
# MPPT settings class and validation regardless of this flag.
SHOW_PV_MPPT_UI = False

# PV "Tracking System" choices. The PV model currently computes fixed panels
# only (single- and dual-axis tracking are not implemented), so while this is
# False the dropdown offers only "no_tracking" and saving writes "no_tracking".
# Set to True to offer single_axis / dual_axis again once tracking is built.
SHOW_PV_TRACKING_OPTIONS = False
