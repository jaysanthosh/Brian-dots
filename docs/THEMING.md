# Wallpaper, colors and icons

Put your files in `~/Pictures/Wallpapers`. Settings → Wallpaper selects the wallpaper. Appearance sets light/dark mode, accent, icons, transparency and Liquid Glass. Menu Bar sets automatic or custom foreground and an optional background.

The Matugen/Noctalia templates from the original setup are in `defaults/templates` and `defaults/theming.json`. On a new install, the bundled fallback provides portable templates without opening Noctalia Legacy first. When a Legacy config exists, its choices and your own templates take priority.

Targets include Kitty, GTK, Qt, Zed, Telegram, Steam, Zen/Firefox, Neovim, Spicetify, OpenCode and OBS when templates are available. A template does not install the app. Some apps need you to import the generated theme or enable custom themes. Plugins and profiles are not distributed as if they belong to every user. Personal development profile hooks are not exported.

In Zen, the profile is found in the installing user's home. Neovim, Spicetify and OBS need their theme settings to use generated files. You can adapt targets in the catalog or use `~/.config/noctalia-legacy/user-templates.toml`.

- App status: `~/.local/state/brianos/theming/status.json`
- Log: `~/.local/state/brianos/theming/apply.log`
- Icons: light/dark banks and tinted renderer in `modules/brianos/layered-icons`.
- Preferences: `~/.config/brianos/shell-config.json` and Settings.

Do not put API keys, browser profiles, conversations, Discord accounts or personal weather data in versioned presets. Choose your weather location in your own Settings.
