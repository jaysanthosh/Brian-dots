# Arch installer · validation report

Public reference `1794e3ed141ccd8920f10b4c42db4530db0656a1`. The measured reinstall used the signed Release `9a8c513756e5314cf61fac407e35270c3b39e5f8`. The clean installs used `c111c10b`.

## Environment and method

The runs used the official Arch Linux x86_64 image from December 2026, with the signature and SHA-256 checked, on disposable KVM machines. The normal profile had 4 vCPU and 5,632 MiB. Each run started from a known overlay, used the same NAT and answered prompts through the same pseudo-terminal.

An external controller marked the four stages with a monotonic clock, sampled CPU, used memory and bytes received by the VM interface, and kept the technical log. CPU is the busy fraction of all vCPU during the stages. Downloads include all traffic the VM received in that interval. Interrupted results were kept as recovery tests and left out of direct comparisons.

## Clean install of `c111c10b`

The official Nix cache was available in both runs. The VM with the [signed Release](https://github.com/jaysanthosh/Brian-dots/releases/tag/arch-c111c10b00ecf8a49fe0a7fb04f36d8fc6beeeab) imported the 19 published paths and recorded `cache=release`. Finder and brianos-anima still needed a local build.

| Metric | Without BrianOS cache | With BrianOS cache |
|---|---:|---:|
| System | 89.29 s | 88.06 s |
| Desktop environment | 11,478.30 s | 3,275.93 s |
| Video and apps | 63.59 s | 62.02 s |
| Session and integrations | 40.68 s | 43.57 s |
| Total time | 3h14min32s | 57min50s |
| Peak memory | 4,431.25 MiB | 3,376.32 MiB |
| Mean CPU | 48.50% | 44.40% |
| Data received | 8,128.30 MiB | 8,201.48 MiB |

In the same revision, the cache cut duration by 70.27% and peak memory by 23.81%. Received traffic grew by 0.90%. The run without the cache reused the VM after two attempts interrupted at the pacman prompt. The run with the cache started from a new clone of the base image. The controller sent `exit` after the success message only in the run without the cache.

The public script checked on 2026-12-15 points to `eaea8d34`. That revision updated Geometry and lets seven of the eight main outputs from the earlier Release be reused when the current revision has no cache. Total time for that public version has not been measured.

## Reference and recovery

The reference hit a repeatable failure after the first Nix install. The socket was active, but `/nix/store` did not exist yet. The candidate starts the daemon before evaluation. After it resumed, the reference spent 11,176.75 s on the desktop environment and 943.73 s on video and apps. The final stage of that run was stopped by the VM shutdown, so there is no comparable full total and no clean-install percentage is claimed.

The candidate was shut down during downloads and builds. Validation found and fixed two more defects. Finder now forces the needed objects into the Nautilus binary. A store with truncated files is checked, repaired and tried once more. After the repair, the install finished with the results below.

| Metric | Recovered candidate |
|---|---:|
| System | 1.85 s |
| Desktop environment | 2,020.68 s |
| Video and apps | 154.33 s |
| Session and integrations | 41.19 s |
| Total time | 2,218.04 s |
| Peak memory | 3,897 MiB |
| Mean CPU | 41.98% |
| Data received | 1,452.53 MiB |

This result measures recovery with partial dependencies. It must not be shown as a clean install with cache. The final Release was not available at the start of that run.

## Paired reinstall

Both revisions ran in sequence on clones of the same installed state, with dependencies available. The earlier revision still had to rebuild its bundle. The candidate reused the valid generation and local cache.

| Metric | Earlier | Optimized | Gain |
|---|---:|---:|---:|
| System | 1.87 s | 1.93 s | -2.79% |
| Desktop environment | 218.84 s | 0.39 s | 99.82% |
| Video and apps | 13.00 s | 14.11 s | -8.58% |
| Session and integrations | 1.88 s | 1.88 s | -0.27% |
| Total time | 235.59 s | 18.31 s | 92.23% |
| Peak memory | 2,343 MiB | 1,040 MiB | 55.61% |
| Mean CPU | 33.58% | 22.96% | 31.61% |
| Data received | 230.19 MiB | 0.02 MiB | 99.99% |

The total gain of 92.23% is above the 40–70% goal for reinstall in this measured state. The small regressions in stages 1, 3 and 4 are within about 1.1 s. The main gain comes from safely reusing the bundle that is already present.

## Limited resources

The automated test covers resource selection. The 17.66 s measurement attributed to 2 vCPU and 4 GiB was dropped. The log recorded two compiler cores and the CPU counters do not match the expected profile. The small configuration still has no validated measurement.

## Cache, integrity and publishing

The free GitHub Actions workflow built the compositor, two Quickshell variants, Noctalia and the full Finder. Release `9a8c5137` has 45 files and 159,189,120 bytes. It has 19 signed Nix paths. All were checked locally, and the eight roots pinned by the installer were checked directly over HTTPS.

An isolated store accepted the original NAR and refused the same NAR without a signature. A truncated copy failed with `Truncated zstd input`. The fallback without a Release and the switch to a local build are covered by pseudo-terminal tests. A real store damaged by interruptions was repaired by Nix, and the next install finished.

The private key stayed only in the `arch-release` environment secret. The workflow receives it on the signer's standard input and does not write it to the workspace. Sources and redistributable licenses come with the artifacts. The Release stays below the 192 MiB project limit.

## Functional coverage

Fifty-two automated installer tests passed. They cover Portuguese, English and Spanish, a narrow terminal, `NO_COLOR`, live activity, stage failure, cancel, Mesa, a simulated NVIDIA route, optional Ardia, Discord, a missing cache and invalid import. On the real VM the bundle, Mesa, Discord, Spotify, the Wayland session, PAM and the Nix socket were checked.

Some limits remain. There was no physical NVIDIA GPU and no graphical session with a monitor to check live acceleration. The NVIDIA path was checked with a Nix expression and a pseudo-terminal. The reference clean install did not finish without interruption, so the goals of 20–40% without cache and 60–85% with cache still have no proven percentage. The numbers above are single observations of the described environment, not medians across machines.

## Reproduce

Run the installer tests from the repository root.

```sh
python tests/test_arch_installer.py
python tests/test_installer_terminal.py
python tests/test_one_command.py
nix --extra-experimental-features 'nix-command flakes' build .#arch --no-write-lock-file
```

The public installer is still distributed with this command.

```sh
curl -fsSL https://raw.githubusercontent.com/jaysanthosh/Brian-dots/main/install.sh | bash
```
