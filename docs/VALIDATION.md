# Export validation — 2026-11-24

Checks run on the exported checkout, without automating the desktop:

- 18 router and shell selector tests passed.
- 12 Quick Look backend and association tests passed.
- 14 Dock tests passed, using the environment with Pillow.
- 3 icon renderer tests passed, using Pillow, NumPy and librsvg.
- The first-run defaults install test passed: it creates files in a temporary home and keeps existing settings.
- Node companion tests passed: call state in and out, participants, speaking, controls, local mute and deafen, ringing DM call and Canary identity.
- Integrator Python sources compiled without syntax errors.
- Inventory check: no tracked upstream file and no rice integration file is missing.
- Exported sources, flake and templates do not depend on personal `/home/pg/...` checkouts.
- A scan for common token and private key patterns found nothing. Account photos, history, caches, personal location and credentials were not exported.

- `nix build .#brianos` finished, including all integrators, sources, icons, Finder and Quick Look.
- `nix flake check --no-build` passed, including evaluation of the example NixOS config.
- The Discord option was evaluated with Canary, PTB and Stable enabled.
- The window title, QML identity, backend and Hyprland rule for Quick Look were checked after the rename.

The shell installed on the development PC was renamed, and its IPC commands responded after activation. Real voice status returned Canary with full metadata and controls available, without restarting the client in this task.

No install was done on a second physical computer, no visual test ran on another GPU, and no real call was made on every Discord channel in this export. Voice tests use fixtures, not proof of a real call on every client. The optional Discord module needs the first manual client restart.

## Widget, island and call photo fixes

- 15 Python voice broker and cache tests passed, including WebP conversion, default avatars, offline cache and client separation.
- 12 capture graph regressions passed: microphone, audio monitor, camera, screen, paused links, suspended stream and disabled stream.
- Renderer Node tests check the name and photo of a DM before you answer, and local mute and deafen updates.
- An isolated Sway/Quickshell session confirmed that hiding the clock keeps the island width, and that closing the gallery keeps the selected style and does not desaturate the widget. The clock rendered with the new refraction over the wallpaper, with no shader link error.
- A real download of a default avatar from the CDN returned a valid PNG with the fixed header. This does not replace validation of a real call on every client or of network conditions on another machine.
- The Dynamic Island page no longer has an internal filter. General Settings search stays available. The official yellow Canary icon has its own identity in the bank and takes priority over the generic Discord file.

## Clock with stable geometry

The real clock component ran through 48 time combinations, including seconds, 12-hour time, stacked format, automatic size and custom font. The fitted font size stayed constant within each setup. Tabular digits and the lack of zoom or stretch during the transition were checked too. In an isolated graphical session, turning off the global preference hid the clock in music and call states while keeping its reserved width.

## Compact music and adaptive tray

- The music pill uses the same configured height as call and idle states, without the extra 26 px outer margin. Circular cover and visualizer sit at the ends with 3/4 px margins. The space reserved for the clock stays available when it is hidden.
- The cover rotates in the renderer, with no per-frame screenshots, and respects pause and reduced motion. The isolated graphical test checked a 26 px height and a 20 px circular cover, compared with the call state.
- The tray analyzes a 32 px image only when the icon changes. A Qt test checked white and black icons, keeping a color image and updating the bar color. The real icons published by Discord, Canary and Steam were also read in a test window outside the main screen.
- After the integration check found a missing import in the tray consumer, it was fixed and the full shell loaded in an isolated graphical session. Isolated component checks were not used as a substitute for that full check.

## Stable thickness in music

The compact music state now has at least 30 px height (4 px above the configured height), a 20 px cover with the default setup and 7 px outer margins on both sides. The pulsing border, reactive halo and elastic deformation are off in this state. The visualizer still reacts to audio. The real component rendered in an isolated session, compared with the 26 px call state and exercised with `beat` toggling between 0 and 1 without changing height or margins.

## Island spacing and simplified gallery

Music height follows the configured island height again, while keeping the reactive deformations off. The menu bar presentation keeps a minimum 4 px gap from the top. The cover and visualizer keep 6 px side margins. The graphical test measured a 26 px height and equal 3 px margins to the left, top and bottom of the call avatar. The image gallery offers one entry, keeping all sizes, formats and resizing in the editor. The island clock is now off by default for new profiles. Saved preferences are not overwritten.

Closing now removes the side activities at the start of hiding (including fullscreen and idle hide), before the main pill finishes shrinking. The bubble merge field updates with it, which stops residual outlines.

## Creative media widgets (2026-11-24)

Six backend tests cover local folders, recursive scanning, hidden files, Unicode paths, symlink loops and cached real-video posters and metadata. An offscreen QML behavior test covers desktop, editor, gallery and lock playback policy, slideshow sequencing, shuffle and cache bounds. Isolated Wayland tests rendered Qt Multimedia video frames, started muted audio, paused and resumed it with desktop focus and locking, and followed forward and backward seeks in a timestamped LRC fixture. Native file and folder dialogs opened above the editor. Shared acceptance handlers stored multiple media files and folder sources, and audio metadata populated empty fields. Gallery and editor components loaded without new QML type errors. Spotify online lyric availability and audible output on other hardware remain target-machine checks.

Follow-up: offscreen tests check the lyrics empty-state option with no player, pending lookup, missing lyrics, available lyrics and disabled lyrics. The compiled icon bank maps Canary and PTB to the same Stable artwork in both light and dark appearance, keeping separate application identities.

Widget editor organization: isolated Wayland checks exercised clock appearance, typography and date navigation, bounded editor geometry, media content pages, completion, multiple-file and folder chooser priority, and audio metadata. Screenshots were checked in the private compositor. Existing widget properties and native dialog ownership are kept.

Widget review: three automated checks validate sound arbitration (own, idle, muted and notification streams versus external playback, MPRIS and quiet resumption), ten pinned OFL font hashes and licenses, and valid and invalid IANA zones. Existing creative-widget tests still pass. Isolated Wayland playback exercised hiding the cover, focus and lock behavior, and external-player suppression. Every registered widget type and the merged Clock gallery loaded. Eight editor content and typography pages loaded without type errors. A recursive font-picker layout was found and fixed before the final build.

The final shell Fontconfig was checked with `fc-match` for all ten new families. Each resolves to its actual bundled family, not DejaVu or SF fallback. This check found and fixed an upstream-only font folder path before activation.

Notification and panel review: real notifications were delivered over a private D-Bus session. Corner and island routes, no duplication, history retention, DND and stable app group counts passed. A separate Qt Quick Test pointer drag moved the real widget editor header. Control Center opened and closed after its exit animation. A captured privacy card image showed "Screen Sharing" and "Helium" centered. See `docs/NOTIFICATIONS.md`.

## Display and widget editing follow-up

- `python3 -m unittest discover -s tests -p test_display_transactions.py`: six fake-compositor tests cover validation, confirmation, separate timeout rollback, failed apply, connector mismatch and profiles. No real display change is made.
- Private Wayland and QtTest probes exercised Remove Widget and Resize Widget through menu clicks, then dragged a resize handle and checked the saved custom dimensions.
- Private Wayland probes checked delayed single and group notification dismissal and rendered populated Displays and Wallpaper pages.

## Wallpaper glass regression

`test_wallpaper_glass.py` renders the real crossfade and wallpaper slot components offscreen and checks their pixels. It reproduces the empty-slot black matte, then checks the fixed colors on first load and after a transition. Run it with Pillow, `BRIANOS_TEST_SOURCE` and `BRIANOS_TEST_QS`. Empty slots must not draw a matte. A private Wayland visual check also confirmed that the Personal Clock glass samples the wallpaper instead of black.

## Runtime efficiency audit

See [PERFORMANCE.md](PERFORMANCE.md) for coverage, measurement conditions and results. Added tests: `test_pipewire_monitor.py`, `test_clipboard_history_cache.py` and optional offscreen `test_runtime_efficiency.py` (needs `BRIANOS_TEST_SOURCE` and `BRIANOS_TEST_QS`). Dock tests also cover bounded and failed thumbnail work and cached desktop entry parsing. Private GUI probes checked resource subscriptions across show and hide, and glass readiness through Dock and Control Center opening and closing.

Panel responsiveness checks are opt-in and refuse the host runtime. Set `BRIANOS_TEST_SOURCE` and `BRIANOS_TEST_QS` to the built source and binary. Set `BRIANOS_TEST_PRIVATE_RUNTIME`, `BRIANOS_TEST_PRIVATE_WAYLAND` and `BRIANOS_TEST_PRIVATE_HYPRLAND` to a separate compositor with read-only Hyprland fixture sockets (signature prefixed `brianos-`). Then run `python3 tests/test_panel_responsiveness.py -v`. The test supplies its own temporary HOME and never falls back to the host Wayland socket. Software-rendered timings are diagnostic. Real GPU, lock and multi-monitor behavior need their own validation.
