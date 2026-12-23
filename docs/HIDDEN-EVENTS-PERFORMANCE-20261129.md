# Hidden island: automatic expansion and audit of 2026-11-29

## Implemented behavior

An automatic expansion that arrives while the island is hidden first reveals the empty capsule. Compact content and side activities stay suspended in that phase. Expansion starts when the reveal animation reaches 98.5% and 24 ms have passed, so the clean capsule is shown first. At the end of the event, the card collapses fully before the idle hide is allowed. New events during the close restart the reveal. Locking or disabling the island cancels the sequence. Reduced motion is respected.

Coordination uses bindings and signals. There is one timer per reveal, fired once. There is no polling or extra process. The special path uses a 240 ms presentation and an expansion response of 0.28. Normal expansion times stay the same. Adapter hooks are checked at integration time to detect incompatible changes in the source code.

## Isolated validation

The test used headless Sway/pixman on a private socket, a temporary HOME/config/cache and no access to the session D-Bus. It loads the real `IslandWindow` and adds frame instrumentation only to the test copy. User session config and the font pointer were not changed.

- Empty reveal → expansion → collapse → hide: passed.
- No frame opened the content before the reveal threshold.
- 12 rapid interruptions and reduced-motion mode: passed.
- Five more full cycles passed. Total time to a nearly complete expansion: 822–1375 ms, including animation, rendering and IPC queries.
- Repeated integration is idempotent. Its hooks were checked.
- Notification normalization passed, including avatars, explicit attachments, fallback, spaces, markup and emoji.
- Icon policy: 450 combinations passed.
- Settings: 48 pages × three cycles per version, 144 navigations, no load errors.
- Settings suite: five tests ran and passed; five environment-dependent tests were skipped. They do not add UI coverage.
- The branding/About test was updated for the native window and passed.

## Memory and responsiveness

Comparison with `neutral-menus-20261129`, candidate `island-reveal-20261129`. These are combined versions, so do not attribute the whole difference to the new island coordination.

| Measure | Earlier | Candidate |
|---|---:|---:|
| Idle shell PSS after the cycles | 554.7 MiB | 544.9 MiB |
| Settings PSS, cycle 1 | 235.9 MiB | 229.8 MiB |
| Settings PSS, cycle 2 | 239.9 MiB | 242.9 MiB |
| Settings PSS, cycle 3 | 243.8 MiB | 237.9 MiB |
| Median Settings navigation + IPC | 204.2 ms | 205.0 ms |
| p95 Settings navigation + IPC | 446.0 ms | 426.2 ms |
| Idle Settings CPU, 1.5 s sample on one core | 0% | 0.67% |

There were 48 panel and shelf open/close pairs per version. Candidate PSS did not grow steadily across the three cycles. Panel IPC median changed from 91.4 to 113.6 ms, while the maximum fell from 537 to 348 ms. This is not enough evidence to claim a speed gain. Neither version used swap in these logs.

## Limits and one open issue

Absolute lack of lag cannot be guaranteed. With software rendering, frame intervals of 77–322 ms still occurred in the five island cycles (cycle p95 26–56 ms). These numbers do not prove smoothness on the user's GPU and monitor. Shaders, image quality, resolution and refresh rate were not changed to improve the measurement.

The local review sources reference a Nix Python environment that no longer exists: `5rziv4y1hvkimk8d1x20k7afh9p5z1qd-python3-3.14.7-env`. That blocks full validation of the battery and shelf workers in those copies. The versioned recipe correctly declares Pillow, GI, PyMuPDF, rembg and onnxruntime. Recovery from cache with local builds disabled (`max-jobs=0`) was tried, but the environment needs a derivation with no available substitute. It was not replaced by an incomplete Python, and no heavy build was run. This dependency must be rebuilt or restored to prove those flows end to end.

The tests cover navigation and the flows above, not every hardware, network, login or service action on each page. These changes were not activated in the current session.

Summary data: [reviews/hidden-events-20261129](reviews/hidden-events-20261129). Reproducible test: `tests/check_hidden_event_reveal_ui.py`. It needs `BRIANOS_TEST_SOURCE`, `BRIANOS_REVIEW_DIR`, `BRIANOS_TEST_QS` and `XDG_RUNTIME_DIR`/`WAYLAND_DISPLAY` from a private compositor.
