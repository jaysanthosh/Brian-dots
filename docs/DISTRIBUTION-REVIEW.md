# Distribution review

This checklist supports the [third-party record](../THIRD_PARTY.md). It separates source review in Git from binary packaging. A successful build does not prove that redistribution is allowed.

## Source and compatibility

- Check the base repository and revision in [SOURCES.json](../upstream/SOURCES.json). Keep authorship notices, license terms, dates and change records for adapted components. Record local changes in history and in the docs that ship with the package.
- Check the music widget, installer, Settings navigation and lock-screen contour against their MIT license notices.
- Check both [Prism](../modules/brianos/rendering/glass/) shader variants for panels and search. Review the effect, blur and capture code separately. The historical notice folder covers earlier versions only.
- Use the [architecture map](ARCHITECTURE.md) to find BrianOS integrators. When a folder moves, update the Nix recipe, tests, scripts and docs. Keep old names that migrate shortcuts, preferences, file associations and login policies.
- Run `python3 tools/build_readme.py` twice after README changes and check that the second run changes nothing. Keep contributor markers in place.

## Check before you distribute binaries

| Group | Evidence to collect |
| --- | --- |
| Shell, Dock and Spotlight | Exact revision, base license, change notices and source that matches the binaries, including build scripts. |
| Shaders | Both Prism variants come from `Prism.frag`. Check the compiled files in `modules/brianos/rendering/shaders/` before packaging. |
| Fonts | Compare the ten widget font hashes with the manifest and include the OFL files. Also check San Francisco, Apple Color Emoji and Lucide separately. |
| Graphics and audio | Record the origin and permission for every icon set, cursor, wallpaper, sound and click. A theme license does not automatically cover all bundled art. |
| Personal settings | Check added files and symlink targets. Remove private copies, credentials, caches, personal settings and captures not meant for publication. |

Some compiled shader files in `upstream/brianos/assets/shaders/` have no matching source with the same name. `grxframe.frag.qsb` is used by `GlassRim.qml`. Find and document the source and terms, or replace the component before you distribute a package that uses it. Remove assets that you cannot redistribute.

## Reproducible checks

Run these from the repository root with a free output path.

```sh
nix build .#arch --out-link result-audit
export BRIANOS_TEST_SOURCE="$PWD/result-audit/shell"
python3 tests/test_distribution_notices.py
python3 tests/test_wallpaper_files.py
python3 tests/test_menubar_session_start.py
git diff --check
```
