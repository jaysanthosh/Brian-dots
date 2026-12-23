# Architecture

`flake.nix` exports the NixOS module and the packages. `flake.lock` pins remote revisions. The base BrianOS tree is vendored in `upstream/brianos`, including editable sources, shaders, assets and licenses. It is not an opaque binary.

`modules/rice.nix` assembles the shell by applying integrators in order: optimization and glass, Rosa, voice, capture, themes, Dock, Quick Look, Settings, widgets, privacy, icons and feedback. This order is part of the build. The final shell is produced in the Nix store and does not depend on development files outside the checkout.

| Part | Source |
| --- | --- |
| Dynamic Island | `modules/brianos/rosa-integrate.py`, `RosaPage.qml`, `voice/`, `island-idle-hide/`, Rosa input |
| [Controls and QuickGaming](controllers/ARCHITECTURE.md) | `controllers/native/`, `controllers/Controllers.qml`, `gaming/Gaming.qml`, `gaming/library/games.py` |
| Finder | `finder/`, `finder-glass.css`, `desktop-profile.py` |
| Quick Look | `quicklook/` |
| Quickshot | `capture/` |
| Dock and stacks | `dock/` |
| Settings | `settings/`, `tahoe-unification/`, `appearance-polish/` and other integrators |
| Widgets | `widgets/media/`, `widgets/image/`, `widgets/system/`, `widgets/layout/`, `widgets/motion/`, `widgets/stability/` and base widgets |
| Menu bar | `menu-bar/layout/` and `menu-bar/symbols/` |
| Control Center navigation | `control-center/navigation/` |
| Dock glass and shader build | `dock/glass/` and `rendering/shaders/` |
| Icons | `layered-icons/`, `icon-styles/` |
| App themes | `theming/`, `defaults/` |
| Performance | `performance/`, `optimize.py`, `fluid-glass.py` |
| Hyprland and shortcuts | `modules/hyprland-lua/`, `modules/infinite-desktop/` and patches |
| Shell selection | `modules/rice/rice-shell.py` |

Short paths in the table are relative to `modules/brianos/` unless noted. The directory keeps the upstream name so patches, imports and existing settings keep working. Visible branding and public commands are BrianOS.

The Nix overlay provides the modified Hyprland and matched portal. The exported module configures the user set in `brianos.user` and does not fix a developer monitor, resolution or username. It does not import personal network, WireGuard, disk or private service modules.

Appearance defaults are in `defaults/` and are sanitized. Caches, clipboard history, calls, recents, profile photos, accounts, passwords and the personal wallpaper library are not exported. Upstream example assets stay available.

When you update the vendored tree, keep the upstream Git inventory and use `git add -f upstream/brianos`: the inherited `.gitignore` ignores names such as `dock/` even when they are tracked upstream. Check the inventory so you do not export an incomplete shell.

See also the [distribution review](DISTRIBUTION-REVIEW.md) for source, compatibility and packaging checks.
