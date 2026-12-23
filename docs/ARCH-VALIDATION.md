# Arch support validation

This work was prepared on a NixOS development computer. It was not installed on a physical Arch machine, and no Arch graphical session was started during these tests.

Checks performed:

- Build of the Arch bundle (`.#arch`) and the Mesa wrapper (`.#arch-mesa`).
- Eight tests: protection against starting the shell on another desktop; the PAM policy with host module paths and preserved includes and controls; and six activation tests in a temporary home covering isolated install, backup restore, keeping an edited file, reinstall, failure rollback and the runtime environment.
- Activation and uninstall of the real bundle in a temporary home. The generated config was checked for developer paths and NixOS command paths.
- Two real rice Lua files checked with `luac -p` after path adaptation.
- Generated launchers checked with `bash -n`. Python sources checked with `py_compile`.
- Eighteen existing shortcut router and shell selector tests passed after state folder adaptation.

The test did not install packages with pacman, write host PAM files, register a session in the display manager, trigger a lock, take screenshots, send mouse or keyboard input, or restart the developer's desktop.

Still to do on the target Arch machine: real graphical start, Mesa/NVIDIA/hybrid drivers, PAM unlock, portal and sharing, audio, native apps started by the shell, and Discord integration for the client you use. The checklist and diagnostic commands are in [ARCH.md](ARCH.md). Builds and file tests do not replace this validation on the target hardware.

## Hybrid NVIDIA on Arch, 2026-12-16

Checked on an Omarchy laptop with Intel Raptor Lake and GeForce RTX 5050, open driver 620.85.02:

- The earlier wrapper used only Mesa because nixGL detection did not recognize the open module name. Hyprland stopped in `initEGL`.
- With the current wrapper, `gpu_check.py` reports `nvidia -> NVIDIA` and `i915 -> Mesa Project`.
- The bundle Hyprland stayed active on the NVIDIA card inside a private headless Weston session with one mapped Kitty window. The earlier wrapper failed in the same test.

This test does not cover a physical monitor, multiple monitors, suspend, host apps or games.
