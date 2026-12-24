# BrianOS repository handoff

This file records the history of the BrianOS repository and its current state. Read it first.

## Original request

The project started from a request for an Arch-based Linux desktop called BrianOS.

The first request was:

- Recreate the Quickintosh dotfiles for Arch or Arch-based systems.
- Rename everything from Quickintosh to BrianOS.
- Change the about section so it shows BrainOS.
- Improve Liquid Glass until it looks polished.
- Improve the Control Center until it looks better.
- Fix any bugs found in the code.
- Make the dotfiles like the user wants them to be like BrianOS.
- Create an installation script like the one in Quickintosh.
- Publish all files to the BrianOS repository.
- Add a description of its features.
- Add the installation script there too.

## Work done

### Phase 1: Source clone and rename

- The Quickintosh repository was cloned into a temporary folder.
- The code was analyzed.
- All visible Quickintosh branding was renamed to BrianOS.
- Settings names and the about section were changed.
- The blue Brian logo was removed.
- No Quickintosh credit remains in the repository.

### Phase 2: Installer

- An installation script was created.
- It supports Arch and Arch-based systems.
- It installs missing tools such as git automatically.
- It handles source fetch, checkout, reset and update cleanly.
- It strips CRLF from installer scripts.
- It gives clear messages for doctor, build and activation failures.
- It checks the installation record after install.
- It wraps session registration with a clear retry note.
- Shell script syntax checks passed.

### Phase 3: README and docs

- The README was rebuilt from scratch.
- It uses only the three user screenshots.
- The copied presentation pages and multilingual landing pages were removed.
- The English, Portuguese and Spanish pages were removed.
- The README no longer links to copied Quickintosh assets.
- Contributor updates are text-only now.
- Main linked guides were translated to English:
  - `docs/ARCH.md`
  - `docs/UPDATES.md`
  - `docs/TROUBLESHOOTING.md`
  - `docs/ARCHITECTURE.md`
  - `docs/WALLPAPER-ENGINE.md`
  - `docs/THEMING.md`
- `docs/ONE-COMMAND.md`, `arch/README.md` and `docs/DISTRIBUTION-REVIEW.md` were rewritten.
- `CONTRIBUTING.md` was rewritten in English.
- `THIRD_PARTY.md` no longer credits Quickintosh and points to a source snapshot.
- Workflows were updated:
  - `update-contributors.yml` updates the README from the text-only contributor tool.
  - `arch-cache.yml` no longer ignores the removed website or site.
  - `tests.yml` step names were updated.
- `.gitignore` was cleaned.

### Phase 4: Control Center polish

Changes in the real QML sources:

- `ControlCenter.qml`
  - Subtle slide-in animation.
  - Rounded edit-grid slots.
  - Lighter drop preview colors and a new radius.
  - Reworked Edit pill with hover detection, hover highlight, scale and cleaner spacing.
  - Hover scale on tiles and a bold state for the added tile.
  - Better button hover with scale and an animated gradient overlay.
  - Taller sliders with a track that grows on hover and press, an animated thumb and a pointer cursor.
- `ControlGallery.qml`
  - Tiles scale on hover.
  - The added state uses a bold label.
- `CCWifiPanel.qml`
  - Footer settings row has a hover pill and animated background.
  - Network rows have rounded corners and hover color and border animations.
- `CCBluetoothPanel.qml`
  - Footer settings row has a hover pill and accent animation.
  - Device rows have rounded corners and hover color and border animations.

### Phase 5: Tests and tooling

- `tests/test_contributors.py` was rewritten for the text-only README.
- `tests/test_distribution_notices.py` was updated to check the README only.
- `tools/build_readme.py` generates the README from the template.
- `tools/update_contributors.py` updates the text-only contributor markers.
- `tools/testing/parent-compat.c` was moved from the deleted presentation tool folder.
- References in tests and `tools/reviews/intelligence/capture-native.py` were updated.

### Phase 6: GitHub profile and profile README

- The GitHub bio was changed.
- The blog link points to the BrianOS repository.
- A new profile repository `jaysanthosh/jaysanthosh` was created.
- A profile README was added there.

### Phase 7: Final cleanup and push

- All changes were committed.
- The commit is `5c9498a`.
- The commit was pushed to `main`.
- The GitHub Actions Tests workflow passed.
- The Binary cache workflow passed. Build and release steps were skipped because the `brianos` Cachix cache is not set up yet.
- The temporary helper `.cloud-attachments/make_readme.py` was removed.

### Phase 8: Documentation and formatting cleanup

- The Portuguese guides were translated to English: `docs/DISCORD.md`, `docs/REPRODUCING.md`, `docs/ARCH-VALIDATION.md`, `docs/ARCH-INSTALLER-BENCHMARK.md`, `docs/HIDDEN-EVENTS-PERFORMANCE-20261129.md`, `docs/MACOS-WINDOWS.md`, `docs/MACOS-SHORTCUTS.md`, `docs/SHORTCUT-AUDIT.md`, `docs/MISSION_CONTROL.md` and `docs/VALIDATION.md`.
- `docs/REPRODUCING.md` now points to `jaysanthosh/Brian-dots` and uses the current module paths.
- A documentation index was added in `docs/README.md`.
- The main README now links the index and the NixOS rebuild guide. The change lives in `tools/build_readme.py`, so the README stays generated.
- The malformed heading in `docs/ONE-COMMAND.md` was fixed.
- `.editorconfig` was added for line endings, final newlines and indentation.
- This handoff file was cleaned up.

### Phase 9: Collaborator updates by v1z1ler

Commits `e72b60c` to `e649944` added more work on top of the earlier cleanup:

- Translated the remaining guides to English: `docs/DISCORD.md`, `docs/REPRODUCING.md`, `docs/ARCH-VALIDATION.md`, `docs/ARCH-INSTALLER-BENCHMARK.md`, `docs/HIDDEN-EVENTS-PERFORMANCE-20261129.md`, `docs/MACOS-WINDOWS.md`, `docs/MACOS-SHORTCUTS.md`, `docs/SHORTCUT-AUDIT.md`, `docs/MISSION_CONTROL.md` and `docs/VALIDATION.md`.
- Added `docs/README.md`, a full documentation index.
- Added `.editorconfig` for line endings, final newlines and indentation.
- Refreshed the contributor list to show `@jaysanthosh` and `@v1z1ler` as code and documentation contributors.
- Polished the README and top-level docs with a cleaner layout, a “Why BrianOS” section, a fit table, a quick-install walkthrough and a legal notice.
- Added an animated README banner, then removed it in commit `c581f8a`.
- Added CI status badges for Tests and Binary cache in commit `e649944`.
- Smoothed Dynamic Island motion: `IslandDashboard.qml` and `modules/brianos/island-shelf/motion.py` now use `OutQuint` for width, height and page transitions while keeping reduce-motion behavior.
- Improved `install.sh` option handling for `--graphics` with a clear missing-mode message.
- Fixed the malformed heading in `docs/ONE-COMMAND.md`.

### Phase 10: Latest repository and profile polish

- README generator updated with more status badges, a Highlights table, a “How it fits together” diagram, smoother-motion notes and a Quick answers section.
- README regenerated from `tools/build_readme.py`.
- Profile README redesigned with a stronger hero, tech badges, GitHub stats cards, BrianOS screenshot and clearer project links.
- GitHub profile bio, display name, repository description and topics refreshed.
- This handoff updated with all collaborator work.

### Phase 11: Installer fixes after the Arch VM test

The one-line installer stopped after `arch/system-setup.sh` on a real Arch VM. The cause was standard input: `curl ... | bash` sends the script on stdin, and `sudo bash arch/system-setup.sh` let `pacman` and other child programs read that same stdin. The rest of `install.sh` was lost, so step 2 and step 3 never ran. `register-session` then failed with `Install first` because the desktop was not installed yet.

Changes:

- `install.sh` now runs its whole body inside a `main` function. At the end it calls `main "$@"` with stdin from `/dev/tty` when a terminal is attached, and from `/dev/null` otherwise. Child programs (sudo, pacman, git) can no longer eat the script. Piped runs and `bash -s -- --yes` args were checked with a local pipe simulation.
- `install.sh` now gives a clear failure message if `system-setup.sh` fails, and says that a failed step can be continued by running the same command again.
- `install.sh` prints a note about `~/.local/bin` and PATH after a successful install.
- `arch/system-setup.sh` uses `--noconfirm` only when no terminal is attached. Normal runs keep the interactive pacman prompts. It also adds the installing user to the `nix-users` group when that group exists.
- `arch/install.sh` checks for `python3` before it starts `install.py`.
- `arch/install.py`:
  - `register-session` no longer prints a Python argparse usage block. It explains that the desktop is not installed yet and shows the two commands to run.
  - `doctor` prints the missing requirements to stderr.
  - A failed `sudo install` for the login entry shows the manual command.
  - A failed Nix build exits with a clear hint about `nix-daemon.socket`, `/nix/store` space and the network.
  - `Activation` is created only for the commands that need it.
- Manual install commands in the docs now use absolute paths under `~/.local/share/brianos/source` so they do not depend on the current folder. Updated `README.md` (through `tools/build_readme.py`), `docs/ONE-COMMAND.md`, `docs/ARCH.md` and `arch/README.md`.
- The docs no longer claim that the raw Arch installer writes `~/.local/share/brianos/builds/install.log`. They now say to read the last error line and run the same step again. The recovery TTY command now uses `~/.local/bin/brianos-session`.
- `tests.yml` now runs `bash -n install.sh` with the other shell syntax checks.

### Phase 12: Nix store fix after the next Arch VM test

The one-line installer reached step 2 on the Arch VM and then failed with:

```
error: opening file "/nix/store": No such file or directory
```

The Arch `nix` package installs the Nix daemon socket, but it does not create `/nix/store`. The old `system-setup.sh` only enabled `nix-daemon.socket`, so the first Nix client failed when it opened the missing store. The installer benchmark already recorded the same failure for the older installer.

Changes:

- `arch/system-setup.sh` now creates `/nix` and `/nix/store` as root, runs `nix-store --init` to initialize the store database, and starts `nix-daemon.service` together with `nix-daemon.socket`. It keeps the Avahi socket enable.
- `arch/install.py`:
  - `doctor` has two new fatal checks: `nix_store` (`/nix/store` exists) and `nix_daemon` (`nix-daemon.service` or `nix-daemon.socket` is active).
  - `doctor` prints the absolute path of `system-setup.sh` when a requirement is missing.
  - New `ensure_nix_ready()` runs before `doctor` for `install`. It creates a missing `/nix/store` with sudo and starts a stopped Nix daemon with sudo. It fails with the exact manual command if sudo fails.
  - The Nix build failure message now points to `nix-daemon.service` and shows the absolute host setup command.
- `docs/ARCH.md`, `docs/ONE-COMMAND.md`, `arch/README.md`, `tools/build_readme.py` and the generated `README.md` explain the store error and the fix command.

### Phase 13: Disk-safe installer and prebuilt release download

The next Arch VM test ran the one-line installer. Nix built Quickshell from source because the `brianos` Cachix cache is not active (it returns HTTP 401). The build downloaded about 6 GiB and copied about 20.6 GiB into the Nix store. The VM disk filled. The compiler reported `the C compiler is not able to compile a simple test program`, and the Nix evaluation cache failed with `database or disk is full` and `Cannot rollback - no transaction is active` in `~/.cache/nix/eval-cache-v6`.

Changes:

- `install.sh` was rewritten with the same options and pipe-safe stdin handling. It now checks for 8 GiB free on `/` before any download, explains the prebuilt download and the larger local-build requirement, and prints the total install time.
- `arch/system-setup.sh` checks disk space first, installs `zstd`, creates `/nix/store`, sets `sandbox = false` in `/etc/nix/nix.conf` only when no sandbox value exists, and adds a `nix-daemon.service` drop-in with `TMPDIR=/var/tmp` so build files do not fill the `/tmp` tmpfs. It restarts the daemon when these settings change.
- `arch/install.py`:
  - `NIX_BUILD` adds `--option eval-cache false` so a damaged evaluation cache cannot break the build.
  - New prebuilt path: `prebuilt_meta()` reads `outputs.json` and `store-parts.json` from the release for the current commit first and from the latest release second. `download_prebuilt()` checks the SHA-256, shows progress, sends the parts through `zstd -dc` into `sudo nix-store --import`, cleans the parts, and retries once. `use_prebuilt()` falls back to a local Nix build when no valid release exists.
  - `build_and_activate()` activates the prebuilt store paths directly and skips all Nix builds. The local build path needs 25 GiB free and runs `nix-store --gc` once when space is low.
  - `doctor` reports `disk_free_gib`. The Nix failure message now explains the disk-full and eval-cache errors.
- `.github/workflows/arch-cache.yml` now also runs on a weekly schedule and on `workflow_dispatch`. A new `prebuilt` job runs when the Cachix credential is missing and the event is not a push. It builds `.#arch`, `.#arch-mesa` and `.#installer-setup`, exports the full closure with `nix-store --export | zstd`, splits it into 1800 MiB parts, writes `store-parts.json` with the SHA-256, size and part names, and publishes the release `arch-<sha>` as latest with `install.sh` and `outputs.json`. Cachix stays the first path when `CACHIX_AUTH_TOKEN` is set.
- Docs updated: `tools/build_readme.py` and the generated `README.md`, `docs/ONE-COMMAND.md`, `docs/ARCH.md` and `arch/README.md`.
- Local checks passed: `bash -n install.sh arch/system-setup.sh arch/install.sh`, `py_compile arch/install.py`, mocked tests of `prebuilt_meta`, `download_prebuilt`, `build_and_activate` and disk checks, `tests/test_contributors.py`, `tests/test_distribution_notices.py`. Linux-only `fcntl` tests run only in GitHub Actions.
- The prebuilt release workflow was dispatched after the push. The first prebuilt release needs the CI build to finish before the fast download path exists; until then the installer falls back to a local build and stops with the disk message on small disks.

### Phase 14: One-command install flow, no compile by default, App Store source fix

The first `prebuilt` CI job (`51538530231`) failed at `brianos-bazaar`: the App Store package set `version = "0.10.1"` but kept the older Bazaar source from the locked nixpkgs (0.9.9), so `tahoe/adapt.py` stopped at the `margin-start: 4;` anchor in `bz-install-controls.blp`.

Changes:

- `modules/brianos/app-store/default.nix` pins the real Bazaar 0.10.1 release archive with `pkgs.fetchurl` and a fixed SHA-256 (`sha256-/0HvidvwC8ik0QswcOtRW4iA8VetgwNa6jR9hArdups=`). The archive was checked locally: `brand.py` and `tahoe/adapt.py` apply without errors and the substituted files exist. `docs/APP-STORE.md` describes the store build.
- `arch/install.py` is now a single complete install command:
  - `ensure_host_setup()` runs `arch/system-setup.sh` with sudo when a host package (nix-store, zstd, pipewire, xdg-desktop-portal), `/nix/store` or the PAM policy is missing.
  - `register_store_roots()` pins the prebuilt bundle and graphics paths with `nix-store --add-root /nix/var/nix/gcroots/brianos/...` so Nix garbage collection keeps them.
  - `register_session()` is shared by `install` and `register-session`; `install` adds the display manager entry itself unless `--no-register` is given.
  - `download_prebuilt()` checks free space once against the uncompressed size, verifies SHA-256 while downloading, then streams the parts through `zstd -dc` into `sudo nix-store --import` and deletes each part as it is sent, so the peak disk use is the uncompressed store size.
  - `build_and_activate()` uses the prebuilt release and never compiles by default. With no release it stops with a clear message. `--build` enables the old source build (25 GiB, hours).
  - `doctor()` treats `nix-store` and `/nix/store` as fatal instead of the Nix daemon, because the prebuilt import needs no daemon. `ensure_nix_ready()` only creates `/nix/store`.
- `install.sh` (one-line) is simpler: uninstall works even when the old checkout is gone, the install path delegates everything to `bash arch/install.sh install`, prints progress step names, and asks to restart at the end (never with `--yes`). Disk check lowered to 8 GiB and runs before downloads.
- `arch/install.sh` runs `system-setup.sh` first when `python3` is missing.
- `arch/system-setup.sh` installs only the needed packages with `pacman -S --needed` and falls back to `pacman -Syu --needed` when the database is stale or a conflict needs attention. Everything else (disk check, `/nix/store`, `sandbox = false`, `/var/tmp` drop-in, cache include, PAM) is kept.
- `arch/update.py` now uses the prebuilt release parts (`prebuilt_release()`, `ensure_prebuilt()`) when the pinned Cachix substitution is unavailable and no optional app is selected. It verifies SHA-256, imports the parts, pins GC roots and links the closure. Source evaluation stays as a last fallback.
- `.github/workflows/arch-cache.yml` `prebuilt` job now runs on push to `main` as well, so every pushed revision gets a release when no Cachix token exists.
- Docs updated: `tools/build_readme.py` and regenerated `README.md`, `docs/ONE-COMMAND.md`, `docs/ARCH.md`, `arch/README.md`.
- New tests in `tests/test_arch_installer.py`: `test_missing_prebuilt_does_not_compile_by_default`, `test_prebuilt_release_activates_without_build`, `test_prebuilt_metadata_is_validated`.
- Committed as `d7743ec` and pushed to `main`. The Tests workflow run `51543554194` passed.

### Phase 15: Bazaar source mirror and profile repolish

The next prebuilt run (`51543554449`, job `159298160608`) compiled most of the desktop, then failed at `bazaar-v0.10.1.tar.gz`: every download from GNOME GitLab returned HTTP 406 to the GitHub runner (`curl: (22) The requested URL returned error: 406`, `error: cannot download bazaar-v0.10.1.tar.gz from any mirror`). The same URL works from a normal machine, so the block is on the GitLab side for that network.

Changes:

- The Bazaar 0.10.1 archive (4,536,299 bytes, same SHA-256) is uploaded as an asset on a new prerelease `sources-bazaar-0.10.1` in `jaysanthosh/Brian-dots`. The download URL was checked: HTTP 200 with the same size.
- `modules/brianos/app-store/default.nix` now fetches the archive from `https://github.com/jaysanthosh/Brian-dots/releases/download/sources-bazaar-0.10.1/bazaar-v0.10.1.tar.gz`. The SHA-256 is unchanged and the custom user agent was removed.
- The profile repository `jaysanthosh/jaysanthosh` got a new README: a wave banner, a row of main buttons, grouped tech badges, a single hero screenshot with a caption, a clean feature table, a centered toolbox, GitHub pulse cards, a Now list and contact links.
- The profile repository description was updated.
- This handoff was updated with the recent changes.
- The Tests workflow then failed in `tests/test_system_updates.py` (`test_source_cache_uses_exact_commits_without_worktree_edits`): temp folder cleanup hit `OSError: [Errno 39] Directory not empty` in `updates/source.git/objects`. Git was still running automatic maintenance in the private source cache. `arch/update.py` now turns off `gc.auto` and `maintenance.auto` for its Git commands via `GIT_CONFIG_COUNT`.

### Phase 16: Reverts, README polish and CI status

- Commit `7ebe918` (Rust lockfile LF fix plus profile polish) was reverted in `bd7b860` at the user's request, because the profile changes looked wrong. The revert also undid the `Cargo.lock` LF change, so both lockfiles are CRLF again on `main`.
- The profile README was polished again without the rejected profile summary card, About heading or Design language section. It now has a hero tagline, feature pills and a Star BrianOS button (`9397d96`).
- `.gitattributes` now has `Cargo.lock text eol=lf` so lockfile edits stay LF on every platform (`9b7b85a`).
- The BrianOS README was polished: a Stars badge, corrected prebuilt wording (no local build fallback by default) and a Star link in the footer (`495e7ea`). `tools/build_readme.py` was updated to match (`22d7fe8`).
- CI status: the `prebuilt` job still fails in "Build the desktop". The run for `bd7b860` failed at that step after about 47 minutes. The run for `7ebe918` (with LF lockfiles) also failed, so the LF change alone does not fix the build. The failing lines near the end of the job log could not be read through the API (the job log download is truncated). Open the failed "Build the desktop" step log on GitHub to read the exact Nix error.
- No `arch-<sha>` prebuilt release exists yet.

## Current state

- Repository: `jaysanthosh/Brian-dots`
- Default branch: `main`
- Latest commits on `main`: `d7743ec`, the Phase 15 Bazaar source mirror (`41286f1`), the Phase 15 git maintenance fix (`c37609b`), the revert `bd7b860`, then the README polish commits `9b7b85a`, `495e7ea` and `22d7fe8`. This handoff commit follows them.
- Installer fixes: Phase 11 (pipe-safe one-line installer, clearer `install.py` errors, absolute manual paths), Phase 12 (create `/nix/store`, start and initialize Nix before the build), Phase 13 (disk checks, Arch-safe Nix settings, prebuilt release download path, CI prebuilt release job), Phase 14 (single one-command install, prebuilt only by default, session registration inside `install`, lighter host setup) and Phase 15 (Bazaar source archive mirror on a GitHub release).
- No prebuilt `arch-<sha>` release exists yet. The `prebuilt` job is still failing at "Build the desktop". Check the latest run and its failed step log before telling a user to install.
- Only the three user screenshots remain in the README.
- No Quickintosh presentation assets remain.
- No copied website or site remains.
- No language selector or language-specific pages remain.
- No blue Brian logo or Quickintosh leaf symbol remains.
- The profile has a clean bio and a polished profile README in `jaysanthosh/jaysanthosh`.
- The README is generated by `tools/build_readme.py`, so edit the template there and run the script.

## Notes for the next contributor

- Read `README.md` first.
- Read the Control Center QML files under `upstream/brianos/ui/topbar/statusarea/controlcenter/`.
- Read the installer scripts: `install.sh`, `arch/system-setup.sh`, `arch/install.sh`, `installer/bootstrap.sh`, and `installer/install.sh.in`.
- Run the local tests if possible:
  - `python3 tests/test_contributors.py`
  - `python3 tests/test_distribution_notices.py`
- A real Arch install and a real QML render have not been done from this machine because the current environment is Windows.
- GitHub Actions is the real verification path for Linux-only tests.
- The Cachix binary cache still needs to be created. The CI `prebuilt` job publishes a prebuilt GitHub release without Cachix on every push to `main`, on the weekly schedule and on `workflow_dispatch`. Check that release `arch-<sha>` has the `store.tar.zst.part-*` files and `store-parts.json` before telling a user to install.
- The prebuilt download/import path has been tested only with mocks on Windows. A real Arch VM install is still the final check.
- The Bazaar 0.10.1 tarball also lives in the `sources-bazaar-0.10.1` release. Update the hash and that asset together if the store version changes.
- The profile README is in a separate repository: `jaysanthosh/jaysanthosh`.
- The `prebuilt` job still fails at "Build the desktop". Read the failed step log tail for the exact Nix error before making more guesses.
