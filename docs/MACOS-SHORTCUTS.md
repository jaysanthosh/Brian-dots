# macOS shortcuts report for BrianOS

Implemented on 2026-12-15. The reference is Apple's [official shortcut list](https://support.apple.com/en-us/102650), with the [Spaces](https://support.apple.com/guide/mac-help/work-in-multiple-spaces-mh14112/mac) and [Mission Control](https://support.apple.com/en-ie/guide/mac-help/mh35798/mac) guides. The sources separate general shortcuts from those that depend on the app and keyboard. The table below describes the behavior implemented in BrianOS.

## Quick guide

Use **Ctrl+Super+/** to open shortcut search in Settings. Search by action name or keys. The list shows active combinations, including custom ones.

[Audit of the 198 entries](SHORTCUT-AUDIT.md)

Super+1–9 switches workspaces. Add Shift to send the window, or Ctrl to pick a tab. Use Ctrl+Super+W/A/S/D to toggle the top, left, bottom and right special workspaces. Alt+Super with those letters sends the window to that workspace.

To save, use Super+S. The bottom scratchpad is on Ctrl+Super+S. Native Ctrl+A and Ctrl+W stay available in apps that accept them. In known terminals, Super+W sends Ctrl+Shift+W, and the profile avoids sending Ctrl+D, which could end the session.

| Flow | Most useful shortcuts |
| --- | --- |
| Text and code | Super+N for a new document or window, Super+S to save, Ctrl+Shift+S for Save As and Super+Shift+P for the command palette in supported editors |
| Browser | Super+L for the address, Super+T for a new tab, Super+Shift+T to reopen, and Ctrl+Super+1–9 to pick tabs |
| Files | Super+E opens Finder, Super+Shift+N creates a folder and Super+D duplicates the selection in a writable folder |
| Multitasking | Super+Tab switches apps, Super+M minimizes, and Ctrl+←/→ switches normal workspaces, as in Apple's [Spaces guide](https://support.apple.com/guide/mac-help/mh14112/mac) |
| Capture and alerts | Ctrl+Super+Shift+3/4/5 for screenshots, Super+Shift+S for selection and Ctrl+Super+N for notifications |

## Profile and keys

The default profile is **macOS**. In **Settings → Keyboard → Keyboard shortcuts → Shortcut profile**, you can choose **BrianOS classic**. The shortcut profile is independent of macOS window management mode. Changing profile reinstalls only the bindings owned by BrianOS. It does not reload the compositor, monitors, plugins or layout, and it does not close apps. If the reload fails, the earlier choice is restored.

| Symbol | Key on BrianOS |
|---|---|
| ⌘ Command | Super. Usually Command on an Apple keyboard and Windows on a PC keyboard |
| ⌥ Option | Alt |
| ⌃ Control | Ctrl |
| ⇧ Shift | Shift |
| ⌫ Delete on an Apple keyboard | Backspace |

The profile keeps the Ctrl shortcuts of Linux apps. Individual customizations have priority. If a custom shortcut uses a combination from the macOS profile, the custom combination stays and the new equivalent can become unavailable. This matters most for anyone who customized ⌘C, ⌘V or ⌘Space earlier. Factory values shown in Settings follow the chosen profile.

The profile applies to BrianOS. Other shells keep their bindings. Physical keys are not changed by XKB. The typing layout stays, and you can review your own modifier changes in Settings.

## Apps and text

Shortcuts are sent by the native Hyprland dispatcher to the surface that already has focus. This bridge does not start a program per key, read the clipboard or change focus. Wayland and XWayland apps keep receiving their Linux combinations.

| Shortcut | Implemented behavior |
|---|---|
| ⌘C / ⌘V / ⌘X | Copy, paste and cut by sending Ctrl+C/V/X |
| ⌘A | Select all |
| ⌘Z / ⇧⌘Z | Undo / redo with Ctrl+Z / Ctrl+Shift+Z |
| ⌘F / ⌘G / ⇧⌘G | Find, next match and previous match, as the app supports |
| ⌘S / ⇧⌘S | Save / Save As, as the app supports |
| ⌘O / ⌘N / ⇧⌘N | Open, new window or document, and new folder or private window, as the app supports |
| ⌘T / ⇧⌘T | New tab / reopen tab, as the app supports |
| ⌘P | Print |
| ⌘L / ⌘R | Address bar / reload, where the app offers these actions |
| ⌘B / ⌘I / ⌘U | Ctrl+B/I/U, for example bold, italic and underline in editors that use them |
| ⌘+ / ⌘− / ⌘0 | App zoom, by Ctrl+equal / Ctrl+minus / Ctrl+0 |
| ⌘, | Preferences in apps that use Ctrl+comma |
| ⌘← / ⌘→ | Home / End, usually start or end of line |
| ⌘↑ / ⌘↓ | Ctrl+Home / Ctrl+End, usually start or end of document, with Finder exceptions below |
| ⇧⌘arrows | The same movement with text selection |
| ⌘[ / ⌘] | Back / forward by Alt+arrow, when supported |

In a terminal, ⌘C/V use Ctrl+Shift+C/V. ⌘F/N/T and zoom have their own forwarding for known terminals, including Kitty, Alacritty, WezTerm, Foot, GNOME Terminal and Konsole. Available actions still depend on the terminal. Shortcuts such as ⌘Z and ⌘S are blocked in this context so they do not send suspend and flow-control keys to the terminal by accident. Ctrl+C and other shell controls still work as usual.

## Windows, desktop and session

| Shortcut | Behavior |
|---|---|
| ⌘W | Close the tab in browsers, known editors and Finder, or the window in other apps. Known terminals get Ctrl+Shift+W |
| ⌘Q | Ask all windows of the active app to close, grouped by app class |
| ⌃⇧⌘W | Close the windows of the active app |
| ⌘H / ⌥⌘H | Hide the active app / the other apps |
| ⌘M / ⌥⌘M | Minimize the active window / the app's windows |
| ⌘Tab / ⇧⌘Tab | Switch windows with the selector, one entry per window. Alt+Tab stays available |
| ⌘` / ⇧⌘` | Cycle windows of the same app in stable address order. Uses the physical key above Tab so it also works with dead keys on US International |
| ⌃⌘F | Toggle fullscreen |
| ⌃← / ⌃→ | Previous / next workspace |
| F11 / ⌘F3 | Show the desktop by hiding windows of the current workspace. Repeat to restore |
| F3 / ⌃↑ | Open the application picker as an overview approximation |
| ⌃↓ | Cycle windows of the current app as an App Exposé approximation |
| ⌘Space | Spotlight |
| ⌃⌘Space | Emoji picker |
| ⌃⇧⌘D | Toggle Dock auto-hide, keeping the Dock enabled |
| ⌃⌘Q | Lock the screen |
| ⇧⌘Q | Open session options with confirmation |
| ⌥⌘Esc | Open Activity Monitor to review and end apps |
| ⌥Volume | Open Sound settings |
| ⌥Brightness | Open Display settings |

Hide and minimize use the special workspaces that the Dock already knows. The origin is kept in the compositor. The selector restores hidden windows when you pick them. Show desktop looks at the current workspace and does not close processes. Close requests use the normal window close protocol, so apps can show an unsaved-document prompt.

## Capture and Finder

| Shortcut | Behavior |
|---|---|
| ⌃⇧⌘3 | Capture the screen under the pointer with the existing tool |
| ⌃⇧⌘4 / ⌃⇧⌘5 | Open the capture selection and its existing controls |
| ⌘↑ in Finder | Parent folder, by Alt+↑ |
| ⌘↓ in Finder | Open the selected item, by Return |
| ⌘I in Finder | Info or properties, by Alt+Return |
| ⇧⌘N | New folder by Ctrl+Shift+N |
| ⇧⌘G in Finder | Location field, by Ctrl+L |
| ⇧⌘. in Finder | Show or hide hidden files, by Ctrl+H |
| ⌃⌘1 / ⌃⌘2 | Icon or list view in Finder. In browsers, ⌃⌘1–9 sends Ctrl+1–9 |
| ⌘[ / ⌘] | Previous / next folder |
| ⌘⌫ in Finder | Move the selection to trash, with no permanent delete |
| Space / ⌘Y in Finder | Quick Look. On the desktop, ⌘Y also uses the existing selection |
| Return in Finder or desktop | Rename, as already implemented |
| ⌥⌘Space | Open a Finder window |
| ⇧⌘H / ⇧⌘D / ⇧⌘O / ⌥⌘L | Open Home, Desktop, Documents and Downloads |
| ⇧⌘C / ⇧⌘K | Open Computer / Network |
| ⌘K in Finder | Open the location field to type a server address |

Home folders use XDG definitions. These folder shortcuts open Finder even when another app has focus. Capture combinations keep the existing BrianOS flow for selection, editor, OCR and recording, with their own actions and interface.

## Relocated older actions

| BrianOS action | macOS profile |
|---|---|
| Open shell settings | ⌃⌘, |
| Default browser | ⌥⌘B |
| Clipboard history | ⇧⌘V |
| Control Center / bar | ⌃⌘C / ⌃⌘B |
| Infinite desktop | ⌃⌘I |
| Toggle float and canvas focus | ⌃⌘T |
| Pin window | ⌃⌘Z |
| Directional focus / pan by mode | ⌃⌥⌘arrows |
| Move window directionally | ⌃⇧⌘arrows |
| Workspace 1–9 | ⌘1–9 |
| Move window to workspace 1–9 | ⇧⌘1–9 |
| Scratchpad / stream / right / left | ⌃⌘S / ⌃⌘W / ⌃⌘D / ⌃⌘A |
| Send window to right / left / stream scratchpad | ⌥⌘D / ⌥⌘A / ⌥⌘W |
| Show special workspaces in the stream | ⌃⇧⌘S |
| Night light / dark theme | ⌃⇧⌘N / ⌃⌘M |
| Turn off monitors | ⌃⌥⌘M |
| Center window | ⌃⌘R |
| Cursor zoom | ⌃⌘+ / ⌃⌘− / ⌃⌘0 |
| Reset canvas zoom | ⌃⇧⌘0 |
| Column width | ⌃⇧⌘+ / ⌃⇧⌘− |
| Replay recorder, start/stop / save clip | ⌃⌥⌘R / ⌃⌥⌘C |
| Recognize music / shell profiles | ⌃⌥⌘F / ⌃⌥⌘P |
| Show shortcuts | ⌃⌘/ |
| Window borders / color picker | ⌃⌘Y / ⌃⌘U |

Other earlier bindings stay when there is no conflict. Single shortcuts can be changed in Settings. Restoring defaults follows the current profile.

## Differences that can still cause trouble

- **App menus** can still show Ctrl even when the Command equivalent works. Key translation does not change third-party app menus.
- **⌘Q** closes windows and does not guarantee that tray apps or services end. Grouping by class can differ from macOS app identity. SIGKILL is not sent.
- **Mission Control and App Exposé** are not reproduced. The shortcuts open the selector or cycle windows. ⌘` order is not the macOS recent order either.
- **⌘W** knows Firefox, LibreWolf, Chromium/Chrome, Brave, Vivaldi, Edge, Ardia, Finder, Code, VSCodium, Cursor, Zed, Kate and GNOME Text Editor for closing a tab. In unknown apps it closes the window through the compositor. Apps with their own tabs may need a specific fix.
- **Text** depends on the app. Home and End can have different meaning in editors, pages and multi-line fields. Option+arrows and Option+Delete keep Linux behavior. There is no general Command+Delete line-delete translation.
- **Terminal** only knows the listed families and keeps control shortcuts. Multiplexers, shells and custom terminals may need their own setup.
- **Finder** does not get column or gallery modes from ⌃⌘3/4. Copy then move with ⌥⌘V, eject with ⌘E, AirDrop and iCloud shortcuts were not added. To duplicate, use ⌘D on the desktop or in BrianOS Finder. Cut and paste can move files. ⌘E keeps the earlier shortcut that opens Finder.
- **Finder search** with ⌥⌘Space opens the window and does not start a global search on its own. ⌘K uses the location field instead of a native macOS connect sheet.
- **Captures** do not reproduce every Apple variant, such as Ctrl to copy only, picking one window with Space, or capturing all monitors at once with ⌃⇧⌘3.
- **Dock** and the selector use Hyprland workspaces. Fullscreen does not create a dedicated Space with macOS meaning.
- **Fn/Globe, Touch ID and Apple special keys** depend on the driver and hardware. Fn-E, Fn-Q, dictation, gestures and Control-click were not added. F3 and F11 may need Fn or function-key mode settings.
- **Shut down and restart shortcuts** were not added. Session options with confirmation are in the menu.
- **Earlier customizations** can use the new combinations. The classic profile and single shortcut reset help with the switch.

## Verification and saved state

The profile is stored in `~/.config/brianos/core/keyboard-profile`, and custom shortcuts in `~/.config/brianos/core/shortcuts.tsv`. The page reads the shortcuts registered by the compositor. Custom settings still have priority over factory defaults.

`tests/test_macos_shortcuts.py` runs the Lua config for both profiles, including reload and customizations. `tests/test_shortcut_groups.cjs` checks search by key, translated text and action. Terminal and Finder shortcut tests check which command the compositor sends. App reaction depends on the app version and the shortcuts set inside it.
