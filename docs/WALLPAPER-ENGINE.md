# Wallpaper Engine in BrianOS

In **Settings → Wallpaper**, open **Show All** in the Wallpaper Engine collection. The library reads Steam directories and local folders without the Steam client. Use **Add folder** in the library to include external projects. Favorites are local. Choosing a lock-screen wallpaper uses the static preview of a project.

In **Workshop**, choose filters and press **Search**. Search starts with free sorting. The bridge uses the account signed in to the Steam client in the background. **Subscribe** keeps the current wallpaper. **Subscribe and apply** waits for the download before selecting the project. Subscribing, removing and installing dependencies need an explicit action. The bridge checks the file ID and target app with Steamworks.

If Steam reports an AppID other than 431960, BrianOS can still check the account subscriptions. Before changing subscriptions, the bridge checks the app and reports the different ID. Close Steam when no games are running and open the official client without extensions that change the AppID. BrianOS uses the active client session without reading cookies, storing credentials or opening another login.

For local videos that match the default options and have no audio, the wallpaper and Liquid Glass share frames from the same Qt decoder. If decoding fails or the project needs controls such as zoom or volume, the engine plays it. For scenes, web pages and videos processed by the engine, each output shares one reader across its panels. The reader works outside the UI, drops samples when busy and uses frames up to 960 pixels on the long side, initially up to 30 times per second. Background playback uses its own FPS limit.

**Customize** collects the author and engine controls. Initial volume is zero. The internet access option applies only to the selected web project. Web projects use a separate namespace through Bubblewrap with the project folder mounted read-only. Isolation also limits web project access to session audio. If the machine cannot isolate, keep the preview. Scenes and videos run in the native engine.

In a playlist, select **Add** for each project, set the duration and enable switching. The optional interval uses local time in `08:00-18:00` format and can cross midnight. Automatic switching only advances inside the interval. Light and Dark targets can choose different projects per appearance.

## Packages and validation

The x86_64 Linux profile can prepare the engine on demand in `$XDG_CACHE_HOME/brianos/engine/package`, using the user cache when the variable is unset. Nix and package access are needed for the first preparation. Development paths:

```sh
nix build .#wallpaper-engine
nix build .#brianos .#arch
python3 -m unittest discover -s tests -p 'test_wallpaper*.py'
node --test tests/workshop.test.cjs
```

The engine is [linux-wallpaperengine-kde](https://github.com/WallpaperEngineLover/linux-wallpaperengine-kde), built from its own Nix recipe with one addition: `packages/wallpaper-engine/frame-demand.patch`. The original engine copies every frame for shell glass. With the patch, it copies only while someone holds a shared `flock` on the output `demand` file. With no reader, it publishes one frame per second and the last frame before a pause. The lock disappears with the process, so a shell failure does not leave copying active.

Your computer never compiles the engine. CI builds and publishes `.#wallpaper-engine-core` to Cachix, and `prepare.py` only downloads it. If the cache does not answer, the installed engine stays in use or the ready build of the original project is downloaded. It shows the same result but copies every frame. A new version arrives in the background and takes effect at the next shell start.

Updates are automatic. The `wallpaper-engine-update.yml` workflow checks for a new version daily, edits `packages/wallpaper-engine/pin.json`, builds with the patch, runs `tests/test_wallpaper_engine_demand.py` and only then pushes the change and requests a new publish. If something fails, the previous version stays and an issue opens.

The [Steamworks WE Manager distribution](https://github.com/WallpaperEngineLover/we_manager/tree/dc17ad38bf2c875f37fa072aaf281efaeb484c1e/patches/steamworks-vote) is assembled on your computer and is not uploaded to the cache. The static preview default comes from the [reference shell](https://github.com/dhrruvsharma/shell). The optional package does not include commercial Wallpaper Engine content.

The `status-<output>.json` file in the cache records renderer success or failure. The persistent cache keeps up to 32 reference frames for previews and colors. Live glass updates use session memory. A valid thumbnail does not prove script, effect or audio compatibility. Steam folder contents stay unchanged while you read and play them.
