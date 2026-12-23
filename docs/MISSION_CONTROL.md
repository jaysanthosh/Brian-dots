# BrianOS — Mission Control Tahoe, Stage Manager, desktop and Dock

## Goal

Rework BrianOS window management to match macOS behavior as closely as possible, using image 6 as the main Tahoe visual reference and the other images as functional references.

The chapters and visual previews of the submitted video (https://www.youtube.com/watch?v=5Em76-OkRxw&t=722s) were reviewed at ten-second steps. Captions were not available, so the full narration was not checked. The features below are completed with Apple's official documentation (https://support.apple.com/guide/mac-help/mh14112/mac).

## 1. Desktop and Dock

### Stage Manager

Group the existing options under System Settings → Desktop and Dock, following image 1.

- Main switch to turn Stage Manager on and off.
- Customize… button that opens a centered modal window that moves by its header.
- Preview of the active desktop with the wallpaper, four tilted miniatures on the left and plain windows. The Dock shows up to six pinned apps in their original order. For videos, use a still frame.
- Recent Applications switch.
- Desktop Items switch.
- Show windows of one application selector, with All at Once and One at a Time.
- Close with OK or Escape, keeping changes that were already applied. In dark mode, use a `#1C1C1E` background and a `#2B2B2D` card.

Sync changes to Control Center right away and keep existing preferences.

### Default browser

Add the Default Browser option, following image 2.

- Show the PNG icon of each browser in the field and in the list of the selector shared with Stage Manager and Desktop position.
- Highlight the option under the pointer or keyboard focus with the wallpaper's main color. Keep the check mark to the right of the selected option and adjust text and mark contrast.
- List installed browsers that support HTTP and HTTPS.
- Apply the choice to the real system associations.
- Sync with the default apps settings and the existing browser shortcut.
- Handle uninstalls and association failures without showing a wrong choice.

## 2. Mission Control — Tahoe look

Rebuild the visual presentation of Mission Control using image 6 as the reference for proportions, transparency and composition.

- Top bar: translucent, blended with the wallpaper and finished with Liquid Glass.
- Desktops: real miniatures centered, with names below.
- Active desktop: subtle rounded blue outline.
- New desktop: round button on the right.
- Remove desktop: round button in the top-left corner of the miniature on hover.
- Windows: proportional previews with rounded corners and natural shadows.
- Dock: visible, working and with the Tahoe finish.
- Background: recognizable wallpaper, keeping its colors and brightness.

### Approved adaptive bar

- When opened by keyboard or gesture, first show the desktop names, as in image 3.
- When the cursor comes near the top area, expand smoothly to the miniatures in images 5 and 6.
- Expand automatically while windows are dragged.
- Collapse when the pointer leaves the area and no operation is running.
- Keep the create button reachable in both states.
- Hide the Dynamic Island on the Mission Control monitor and restore it on exit.
- Center the create button at the bar height, and center the PNG icon inside the circle.
- Use a reversible transition: 280 ms to expand and 240 ms to collapse. Scale miniatures proportionally from the top and move names and windows in sync.
- Highlight the miniature under the pointer in white, keeping the windows and wallpaper of the current desktop. Tab previews another desktop from the keyboard.

### Layout and animation

- Spread windows over the available area while keeping their proportions and relative positions.
- Avoid overlaps, clipping and large empty spaces.
- On window hover, show the name and highlight the outline with the wallpaper's main color. Hide the outline during drag.
- Animate each window from its real position to its Mission Control position.
- Play the reverse transition on exit.
- Respect reduced motion and transparency settings.
- Use PNG files only for interface icons.

## 3. Features from the video

01:48 Stage Manager activation, customization and group management
07:38 Window overview and selection through Mission Control
08:38 Creating and managing multiple desktops
10:34 Assigning apps through the Dock context menu
12:01 Per-desktop wallpaper (in the reference). BrianOS uses the same background on all desktops.
13:00 Deleting desktops and moving their windows
14:17 Keyboard shortcuts
15:52 Trackpad gestures
16:18 Secondary-click options

### Desktops and windows

- Create up to 16 desktops from Mission Control, keeping existing BrianOS special areas.
- Create empty desktops without switching to them automatically.
- Drag windows between desktops or onto the create button.
- Reorder miniatures by drag, keeping each desktop's identity.
- Show fullscreen apps as separate spaces, identified by name.
- Allow leaving fullscreen from the matching miniature.
- Move windows to a neighbor desktop when a desktop is deleted.
- Stop the last normal desktop from being deleted.
- Pick a window to close Mission Control and restore its focus.
- Cancel operations with Escape, keeping the earlier state.
- Use the same wallpaper on all desktops and their miniatures. On migration, take the background of Desktop 1 and keep per-monitor settings.

### App assignment

Add the Options → Assign To submenu to the Dock context menu.

- All Desktops
- This Desktop
- None

Save the assignment by app identity, including after restarts. Update assignments when a desktop is removed and respect manual window moves.

### Stage Manager details

- Group and separate windows by drag.
- Keep window position and size when switching groups.
- Reveal recent apps from the left edge when they are hidden.
- Show group windows in Mission Control.
- Restore all windows when the feature is turned off.

### Shortcuts and gestures

Add the macOS equivalents to the matching keyboard profile, keeping custom shortcuts.

- Control + ↑ for Mission Control.
- Control + ↓ for windows of the current app.
- Control + ←/→ to switch desktops.
- F3 for Mission Control, when available.
- Vertical gestures to open and close the overview.
- Horizontal gestures to switch desktops.

## 4. Technical integration

- Work in the BrianOS repository with QML, Quickshell and Hyprland.
- Build on the existing workspace-overview components and keep one shared data source for Mission Control, the Dock, indicators and Control Center.
- Reuse the per-monitor wallpaper service and the app association backend.
- Add saved state for desktop order and app assignment, keeping current settings compatible.
- Keep existing window modes, special areas, multiple monitors and different scales.
- Avoid continuous captures and needless work while Mission Control is closed.
- Update translations and visuals through the existing project tools.

## 5. Validation and delivery

- Run existing tests for Mission Control, Stage Manager, Dock, default browser and wallpapers.
- Add tests for create, remove, reorder, drag, app assignment, fullscreen and focus restore.
- Visually check empty desktops, one window, several windows, multiple desktops and different resolutions.
- Compare captures of the collapsed and expanded states with the six references.
- Test light and dark themes, accessibility and animation interruption.
- Run graphical tests in an isolated compositor without touching the user's current session.
- Build BrianOS, fix regressions, review the changes, commit and push to GitHub.
- Report the pushed hash and any physical tests or features that could not be checked.

## 6. Goal and authorization

The full plan was approved by the user. The adaptive bar was approved too.

When work is allowed to start, create the goal with the full text of this plan, including features, references, validation criteria and delivery. Check the recorded content to make sure the goal was not replaced by another summary or marker.
