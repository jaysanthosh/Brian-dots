# Discord in the Dynamic Island

## What each mode detects

The shell watches PipeWire to detect basic calls. A Discord/WebRTC input and output pair can show a call even without the companion. This **does not** give the channel name, avatar or speaker.

For the full integration, the companion runs inside the renderer of a modified client and publishes voice metadata only to `127.0.0.1:6891`. It does not read messages, ask for a token or send audio. The broker runs while the island is enabled and unlocked. Do not expose the port to the network.

Default priority: **Canary → PTB → Stable → Equibop**. You can change it in Settings → Dynamic Island → Voice calls. DM and server calls are supported. Streamer mode can hide names and details as you prefer.

## NixOS: recommended declarative install

```nix
brianos.discord = {
  enable = true;
  clients = [ "canary" ]; # or [ "canary" "ptb" "stable" ]
};
```

The module builds Equicord with the companion and installs the selected channels with that mod. Do not install another variant of the same channel with a different module at the same time. Remove the duplicate package or adapt your own derivation. If you use your own plugins or a custom distribution, add the companion to your existing mod instead.

After the rebuild, **restart the client yourself** when you can leave the call. A client that was already open keeps running the old code. The shell and the installers do not end your call to force a reload.

## Equibop

Open Equibop once to create its configuration, then run:

```sh
brianos-discord-install
```

The installer keeps the build you chose, adds the companion and uses `equicordDir` when needed. It needs the ASAR and configuration that Equibop creates. Restart Equibop after the install. Backups stay in `~/.local/state/nixos-rice/voice-backup/`.

## Existing Vencord or Equicord in a writable folder

For a mod already installed in your home:

```sh
brianos-discord-install --renderer /path/to/your/mod/renderer.js
```

Use the real `renderer.js` of the mod. Do not use an invented file or authentication files. The command keeps a backup and stops the companion from being added twice. For read-only files in `/nix/store`, use the declarative option above, or add `modules/brianos/voice/discord-bridge.js` to the renderer in your Nix derivation's `postInstall`.

## Discord managed by Shade

The installer finds running clients in managed `clients/.../resources` folders, keeps the bootstrap and adds a separate Electron hook. It only changes formats it knows. The public ASAR packager comes in the bundle. Unknown formats or layouts need an adapter and are never overwritten blindly.

With that Discord open, run:

```sh
brianos-discord-install
```

Restart it later, when you prefer. The integration does not include Shade, its private code, keys or licenses. Install the client legitimately on your own.

## Updates and limits

A separate monitor watches known folders with inotify and puts back hooks that updates replace. It never restarts the client. Bootstrap repairs take effect at the next start. A change in Discord's private APIs can still need a companion update. Compatibility with third-party updates is not guaranteed forever.

In basic external mode, the island does not invent participants, photos or working buttons. When full metadata arrives from the companion, it takes priority.

## Test without ending the call

```sh
brianos ipc call voice status
```

- `active: true`: a call is detected.
- `external: true`: PipeWire fallback, without full metadata.
- `metadataClients`: clients that published metadata.
- `controls: true`: controls are available for the published session.

If you see only the fallback, check which Discord executable or install you opened. Restart the client that got the companion, enable the integration in Settings and check Streamer mode. If nothing appears, check that Discord uses the session's PipeWire or PulseAudio, and that the island is not disabled, locked or hidden in fullscreen.

More details and tests: [voice technical README](../modules/brianos/voice/README.md).

## Incoming calls in the island

The companion publishes the `incoming` state for DM and group calls that ring for the local user. The island expands the card and offers accept (green) and decline (red) when the client provides those methods. Clicking the rest of the card collapses the island without rejecting the call. A caller cancel clears the card. An incoming call has priority over another connected call.

Do Not Disturb stops the automatic expansion. Turn the expansion on or off in Settings → Dynamic Island → Voice calls → Expand incoming calls. After you install this version, restart Discord by hand when you can end the call. An already open process can keep the old companion.

Other apps can send a notification with the category `call.incoming` (or `x-brianos.call.incoming`) and the actions `accept`/`answer`/`call.accept` and `reject`/`decline`/`call.reject`. The island calls the actions that the app publishes. It does not simulate clicks or capture credentials. Normal message notifications are not treated as calls. The app must close the notification when the call ends or is answered. An answered call can still be found by PipeWire when the app publishes active streams with `media.role=Communication` or `phone`.

There is no universal Linux API to answer calls in any app. Apps that do not publish state and actions need their own adapter. Browsers that do not expose the communication role on PipeWire cannot be classified as a call only because they use the microphone. Controls and participants are not invented in the fallback.

### Shell ringtone

Settings → Sound → Incoming Calls lets you enable the shell ringtone, set the volume and pick Opening (FaceTime), Reflection or a local file. Opening is the traditional FaceTime sound used by this desktop. The default can differ by macOS version or settings. The Apple sound sources are in `modules/brianos/voice/ringtones/SOURCES.json` and keep their original rights.

The shell ringtone stops when you answer, decline, collapse the card, when the call ends, when you leave or lock the shell, or when Do Not Disturb is on. It does not change the sound settings of apps. To avoid two ringtones at once, turn off the app's own ringtone when you use the shell one. Do Not Disturb mutes sounds from the shell. It cannot stop all audio that third-party apps choose to play.

### Photos and access indicators

Photos received as WebP, GIF, JPEG or PNG from the official CDN are converted to 256 px PNG, including before the receiver answers. The cache keeps the last photo through network failures, and download attempts do not block mute or deafen events. Default Discord avatars are accepted too. The conversion follows the [image formats and sizes documented by Discord](https://github.com/discord/discord-api-docs/blob/main/developers/reference.mdx#image-formatting).

The microphone indicator shows an active capture connection in PipeWire. It does not confirm that your voice is sent over the network. A client can keep the microphone open without sending audio in the call. Suspended or disabled streams and paused connections do not turn the indicator on. A real active capture is still shown. Per-app exceptions stay in the privacy settings.

## Automatic repair, independent of the shell

For writable clients and mods that are already installed:

```sh
./tools/install-discord-auto-repair.sh
systemctl --user status brianos-discord-watch.service
journalctl --user -u brianos-discord-repair.service -n 20
```

The installer copies only the companion and its installer to the user profile and enables a per-user inotify monitor, without polling. Discovery finds running managed executables and official modules in `~/.config/{discord,discordptb,discordcanary}/app-*/modules/discord_desktop_core*`, even when the client is closed. A lock stops installs from running at the same time as the shell guard. Companion files are replaced atomically, including when an earlier install made them read-only. Guard failures are retried and not marked as done.

The monitor does not restart Discord or the call. When an update replaces the bootstrap and the client starts without the hook, the repair prepares the next start. Close and reopen the client when you can. Node and the public ASAR packager from the bundle are used for packed clients. The official module does not need ASAR repacking. Unknown formats are refused and logged to the journal. No credentials, messages or audio are read.

The monitor waits for write and rename events in the client folders. A burst of updates is grouped for three seconds. Errors get up to three retries with a growing delay. Files that are already fixed are checked by the ASAR header without unpacking the whole package. Before replacing a file, the installer compares inode, size and time to avoid overwriting an update that runs at the same time. The old timer is disabled, and the shell guard yields to the separate service. `tests/test_discord_watch.py` checks real events, grouping and no repairs while idle in a temporary home.

The repair package also includes `electron-menu.cjs`, which the companion needs. The public ASAR packager is pinned in the BrianOS bundle: the installer looks for `BRIANOS_ASAR`, the command in `PATH`, or the registered bundle. The old `Shade/ShadeSelfbot/node_modules` folder stays only for compatibility. The service uses the separate `brianos-discord-repair` command. It does not overwrite the `brianos-discord-install` launcher managed by the Arch installer. Files that are already fixed do not need repacking. The install test uses a temporary home and a fake `systemctl`. The real ASAR test checks a bootstrap roundtrip and binary bytes, and also checks that the companion update is idempotent.

## Official client and call photos

Official per-user installs load the companion through `discord_desktop_core/index.js` of the installed version. The installer keeps `module.exports = require('./core.asar')`, adds only its own hook and backs up the original. Unknown formats and entries redirected by symlink are refused. No credentials are read. The monitor also follows the creation and replacement of these modules in Stable, PTB and Canary.

Without this hook, external detection can show only the app's initial letter, because the audio process gives no participant photos. After you install the repair, the next Discord start loads the metadata and avatars. The repair does not restart the client. You still need to confirm a real call and the photo download on the session network after that start. Tests with fixtures do not replace this confirmation.

### Official Discord without a mod: multiple runtimes

The official client can share `webpackChunkdiscord_app` between the app and helper runtimes. The companion checks every cache returned by the callback instead of keeping only the last one, which may not contain the voice stores. This removes the need for Vencord or Equicord to find participants and avatars. `voice/test-store-discovery.cjs` replays the PTB runtime sequence and checks avatar publishing. The fix was also checked in real calls on the official Stable and PTB clients, with the photo visible in the compact island and in the expanded card.

### Automatic install and updates

The Arch install includes the repair files and user units, with backup and rollback by the installer. Login and the BrianOS session start the single monitor automatically. You do not need to run the mod installer. On NixOS, the unit is installed with `brianos.enable`, even when the Equicord client option is off. That option stays optional.

The monitor handles the official `app-*` folders and numeric versions such as `0.0.118`. It watches new folders and repairs replacements of the voice module. At rest it blocks in inotify, with no polling timer. A burst of writes is grouped. Folder discovery repeats only when the structure changes. The service does not restart Discord or calls. If an updater starts the client before the repair finishes, the fixed hook loads at the next start. Future incompatible Discord changes are logged and refused without overwriting unknown files. Compatibility with a third-party internal API is never promised forever.

### Native call controls in auxiliary runtimes

Discord's auxiliary webpack runtimes can export RPC proxies that advertise arbitrary properties as functions. Capability discovery rejects these generic property-access wrappers and selects the real local audio and channel actions. It uses the client's default audio context and reads `isSelfMute`/`isSelfDeaf` (or the older getter names), so local state follows the actions immediately. Tests cover those proxies before genuine exports in Stable, PTB and Canary fixtures. The repair was also checked in a real official PTB call: mute, unmute, deafen, undeafen and disconnect, with audio preferences restored afterward.

### Call wave

The compact bubble overlays two waves in 16 bars. Received WebRTC audio enters from the left in green. The input signal connected to the client, before Discord's internal processing, enters from the right in translucent yellow. The meter reads 64 ms blocks in memory. It does not save audio or send it to the companion. The input monitor stops when the bubble is hidden or the client reports mute. Without a compatible stream, the interface uses the speaking state from the companion and does not measure volume. In group calls, the green side is the mix of the participants.
