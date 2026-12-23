# macOS window mode

BrianOS uses **macOS** as the initial policy in normal workspaces without a saved choice. The initial keyboard profile is **macOS**, independent of that policy. Earlier explicit choices stay valid.

In **Settings → Windows and effects → Window Management**, pick macOS, Dwindle, Canvas or Scrolling. The layout shortcut cycles through these four modes. The choice is saved per workspace. Other shells keep the earlier three modes.

## Implemented behavior

- Normal windows open floating and do not rearrange other windows. Focus follows the click. Hovering the pointer over another window does not change focus in macOS mode.
- Maximize from the BrianOS and Finder controls fills the usable area and keeps client decorations. Restore uses the floating geometry the compositor kept. Fullscreen stays available through the existing shortcuts.
- Minimize from BrianOS controls, Finder, the native protocol and the macOS shortcut profile captures the window and animates its texture in a mesh to the matching Dock icon. Restore runs the path in reverse.
- The Dock briefly shows during the animation. The real window stays alive in a hidden workspace, with no doubled compositor animation. Address and PID identify the client.
- Captures stay in memory only, with a limit of 12 windows. They are not written to disk. Closing the window or locking the session frees the captures. Without a capture, with reduced motion or after a shell restart, the operation uses direct restore or minimize.
- The animation overlay takes no keyboard or pointer input and exists only during the operation. Capture failures have a time limit and use the direct operation.
- Leaving Canvas or Scrolling runs the existing cleanup before the new mode is applied. Returning to Dwindle undoes only the floating that macOS mode manages, keeping dialogs that were floating from the start.

## Fix for flicker when switching shortcuts

The earlier switch called `hyprctl reload`, which reapplied the full compositor config. The config now records the handles of its own bindings. The operation disables those handles and installs the bindings of the chosen profile. Plugins, monitors, animations and window policy are not reloaded. Failures restore the earlier preference.

## Remaining differences

This work approximates macOS interaction. It does not turn Hyprland into Apple's WindowServer. Linux apps keep their own decorations, menus and internal shortcuts. Buttons drawn by the app itself may pick fullscreen instead of maximize. Some apps ignore the minimize protocol. There are no universal global menus, native Apple Spaces or guaranteed identical touchpad gestures on every touchpad.

The effect uses a mesh and the last captured image, not Apple's proprietary Genie compositor effect. Video freezes for the few milliseconds of the animation. When the Dock publishes no icon, the bottom center of the screen is the target. Maximize in another app can follow its own rules.

## Validation

Validation runs in HOME, runtime and D-Bus contexts separate from the active session. Lua tests cover minimize/restore, workspace, reused PID, alternative modes, decorated maximize and fullscreen. Shortcut tests cover reinstalling without duplicates and rollback. The Nix build compiles shaders and the Finder integration. More evidence and graphical test limits are in the delivery report.

References: [windows on macOS](https://support.apple.com/guide/mac-help/work-with-app-windows-mchlp2469/mac), [Apple shortcuts](https://support.apple.com/en-us/102650).

Validation of this work: `nix build .#arch`; the config activated in a temporary HOME passed `Hyprland --verify-config`; 20 installer tests, 13 updater tests, 13 Finder tests, 9 customization tests and 2 macOS profile/policy tests passed. Buffer capture and both shader directions rendered in private Sway. Capturing a Hyprland toplevel could not be checked in that environment because the nested backend failed to agree on the protocol version with Sway and Weston. Full test discovery also finds an existing `test_spotify_bridge` name collision, so the related sets above were run separately.

## Removal of the extra decoration and animation response

The extra app bar and its Settings option were removed. No button plugin is installed. App-owned controls stay the responsibility of each app. The macOS shortcut profile stays the default.

The Genie effect keeps the composed glass image and draws the shadow with the mesh, using the color, range, offset and power reported by the compositor. The shadow follows minimize and restore. It is not a rectangular crop of the wallpaper. The real window has no doubled animation while hidden and gets its config back after restore.

The fixed 220 ms wait was removed. One native query gets the geometry and shadow parameters, with no Python start and no chained queries. Restore uses the image already in memory at once, or restores directly when there is no image. The transition uses a two-phase funnel with the same path in both directions. The duration is 480 ms, with no fixed delay before it starts. The Dock origin is computed at the rest position, without waiting for the reveal animation.

The package and the capture module use the same pinned Hyprland version and are part of the persistent generation. The Arch/NVIDIA install case is deferred and not part of this change.

Capture uses a hidden texture source (`hideSource`), which stops the monitor copy from being drawn in the overlay. The real window is hidden only after the first animation frame is shown, and the last frame stays while the native restore is shown. The shadow offset uses the `Config::VEC2` type from the Hyprland ABI, with bounds checks. Reading it incorrectly as `Vector2D` could produce huge coordinates and meshes off the screen.

Visual check of this revision: minimize and restore were recorded in private Hyprland with the same glass and capture plugins. Frames were checked at normal speed and in slow motion, including the start, the funnel, the target and the switch back to the real window. The capture stays outside the visible scene, with no cursor, and the first frame is shown before the client is hidden. The Dock origin is frozen during each transition. The effect is close to the Genie path. Pixel-for-pixel equality with Apple's proprietary compositor is not claimed.

Later fix: restoring a minimized window now uses the active workspace at the time of opening, even if it was minimized on another workspace. The capture also stays positioned off screen, not only hidden, and the shader shows only when the texture is ready. Shader output is limited to colors with valid premultiplied alpha. The animation namespace is explicitly excluded from glass on every config reload.

## Focus and window switching

- **Alt+Tab / ⌘Tab** show one entry per window, newest first, with minimized windows at the end. When an app has several windows, the label shows the title. Picking a minimized window restores it.
- The panel appears only after 100 ms. A quick tap switches windows without creating the keyboard-capturing surface. The compositor reports the release of Alt/Super (`switcher-release`), because the surface may not have the keyboard yet at that moment. Once shown, focus waits for the panel to close. Hyprland refuses window focus while a layer has exclusive keyboard.
- Hyprland focuses without raising. In macOS mode, `macos-windows.lua` raises every window that gets focus, whether from the Dock, ⌘`, notifications or menus.
- Hovering the pointer over the desktop no longer takes the keyboard from the active window, and clicking the desktop always gives it back. The policy lives in `brianos-capture-guard` (`focus-restore-policy.hpp`) and works with `follow_mouse` 0 or 2. macOS mode uses 2: only a click moves the keyboard, but the pointer belongs to whatever is under it. That lets the Dock notice when the pointer leaves and lets scrolling reach unfocused windows. Clicking the desktop still gives it the keyboard.
- The Dock picks the last window used in the compositor's current history. Running icons keep their position when a window is raised.
- Picking another window while a restore is still animating keeps focus on the picked window. The restored window returns without taking the keyboard. This rule applies only in macOS mode, because in the other modes the pointer alone moves focus.
- An app that activates its own minimized or hidden window (notification, link) used to make Hyprland open the `special:hidden_*` workspace as an overlay that trapped focus. `macos-windows.lua` now returns the window to the desktop.
- The window's current workspace decides whether it is minimized. The in-memory record keeps only the origin and does not stop a window brought back another way from being minimized again.

Tests: `tests/test_window_switcher.mjs`, `tests/test_minimize_dock.mjs`, `tests/test_dock_focus.py`, `tests/test_macos_windows.py`, `tests/test_macos_shortcuts.py` and `focus-restore-policy-test.cpp` (run in the plugin build).
