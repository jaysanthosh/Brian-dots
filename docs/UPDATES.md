# Update BrianOS

**Settings → General → BrianOS Update** compares the installed revision with the public `main` branch of `jaysanthosh/Brian-dots`. An update contains the complete desktop: Hyprland, plugins, shell, Finder, portals, assets and the pinned `flake.lock` inputs. Ardia, Discord and the graphics wrapper are included when BrianOS installed them. Personal packages and system updates stay with your distribution tools.

The same command used for the first install detects an existing install and runs the updater.

```sh
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash
```

The installed launchers expose the operations below.

```sh
brianos update check
brianos update install
brianos update download
brianos update apply
brianos update status --json
brianos update configure --auto-download true
```

**Update now** prepares a full generation and checks session compatibility. When the compositor and its plugins stay compatible, it restarts only the shell and checks that monitors, refresh rates and wallpaper were preserved. Open apps keep running and use the new version when reopened. If apply fails, it restores files and the previous generation before trying to recover the shell.

**Download in background** keeps the current session and leaves the generation ready for the next login, even without a network. Changes to the Hyprland binary, rendering plugins, portal or graphics wrapper may need this step. Compatible configuration is reloaded during an immediate update. The updater never logs you out.

**Download updates automatically** is on by default and can be turned off in Settings. A user timer checks every six hours with a five-minute initial delay and a small random delay. Downloads use low priority and continue after Settings closes. Nix reuses store paths and configured caches. Links in the prepared generation keep its dependencies protected from garbage collection.

If a revision needs a NixOS integration module change, **Prepare system** appears. It opens a terminal for administrator approval, preserves the host configuration and prepares the next boot. The desktop update waits for the restart. You can also start this step with `brianos update setup`. Your own changes inside the integration block are kept and must be reconciled before preparation. Desktop updates that do not change the system do not run `nixos-rebuild`.

Status and errors are in `~/.local/state/brianos-arch/updates/`. The build log is `build.log`. Jobs started from Settings also appear in the user journal as `brianos-update-job.service`. Incomplete downloads can repeat using the Nix cache. A shared lock blocks two installs at the same time.

Old installs receive the updater when you run the published installer again. Development builds without a release show as a local build. Manual NixOS module installs without a per-user installer record continue to update through the host flake.

## Immediate apply and pending update

Shell-only changes apply with an automatic shell restart. Desktop configuration changes apply with a reload and verification; they do not ask for a new login. If session components are incompatible, Settings shows a notice with the downloaded version, the reasons and a button to open the session menu. The prepared download is reused: clicking install again does not query the network or rebuild.

When the compositor and driver stay the same but plugins or session services need a new login, the updater applies the compatible shell and apps immediately and keeps an immutable generation with the previous configuration and libraries. The full version stays ready for the next login. The notice says the apply was partial. Compositor binary or graphics wrapper changes wait for a full new session.

Downloads stay automatic by default. The build uses one shared evaluation for the complete package, reuses the downloaded generation and limits the build to one job with up to four cores. The service gets low CPU and I/O priority and a 200% CPU limit, which reduces competition with the desktop. Duration still depends on cache, connection and changed components.
