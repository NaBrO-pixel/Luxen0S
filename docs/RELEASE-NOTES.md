# LuxenOS release notes

## Unreleased (dev branch) - feature expansion and Debian 14 preparation

Base: Debian 13 "trixie" (unchanged default). Everything below was added on
top of the existing desktop; no existing app, hook or file association was
removed.

### New applications
- **Update Manager** (`luxenos-update-manager`, replaces the terminal-only
  "LuxenOS Updater" launcher entry; `luxenos-updater` stays for terminals):
  Debian/security/Flatpak/firmware/Android updates, download-only, history,
  logs, schedule, daily "updates available" notification (user timer).
- **Hardware** (`luxenos-hardware`): devices, drivers, firmware versions,
  compatibility checks, Secure Boot status, copyable report.
- **Notifications** (`luxenos-notifications`, Super+Shift+N): history,
  grouping, per-app allow/silent/block, sounds, Do Not Disturb.
- **Personalization** (`luxenos-personalize`): the whole look in one window,
  writing only through `luxenos-glass`, theme packs and the wallpaper engine.
- **Desktop widgets** (`luxenos-widgets`): clock/calendar, weather
  (Open-Meteo, no account), CPU, memory, battery, network, storage, music.
- **Android** (`luxenos-android`), **Phone Connect** (`luxenos-phone`, KDE
  Connect on request), **Windows Programs** (`luxenos-wine-manager`),
  **Plugins** (`luxenos-plugins`), **Assistant** (`luxenos-assistant`,
  Super+F1, offline).

### Improved
- Launcher: calculator, unit conversion, settings search, web shortcuts,
  recent searches, typo-tolerant app search, plugin results.
- Workspace overview: previews of on-screen windows, rename/close
  workspaces, per-workspace wallpapers, arrow keys.
- Restore Center: Btrfs snapshots page (create, delete, retention, rollback
  where the layout allows it); pre-update snapshots.
- Software Center: AppStream names/descriptions/screenshots, Flatpak page,
  Debian/Flathub duplicates linked instead of listed twice.
- `.exe` handler: per-program Wine prefixes (`--prefix`, `wine-apps.list`).
- `luxenos-glass`: icon theme, cursor theme/size, bar position.
- Wallpaper engine (`luxenos-wallpaper`): per monitor, per workspace,
  slideshow; theme packs use it.
- `luxenos-updater` takes the shared package lock and honours
  `DOWNLOAD_ONLY`; Welcome no longer claims updates are automatic by default.

### Fixed: boot screen, window buttons, VM screen size
- Boot screen (#16): GRUB menu and Plymouth splash use Debian 13's own artwork
  with Liquid Glass panels, at any aspect ratio. The graphical `wlgreet` login
  now really starts (it was installed, but `luxenos-greeter` did not find it).
- Windows (#30): minimize, maximize/restore and close buttons in title bars
  (patch on SwayFX 0.5.3), and in the header bars of GTK apps.
- Virtual machines (#31): `luxenos-display-fit` follows the VM window size
  instead of leaving black bars. `spice-vdagent` added.
- Existing users keep their own `~/.config/sway/config`: add
  `exec_always luxenos-display-fit` to it, and the Super+M lines from
  `/etc/skel/.config/sway/config` if wanted.

### Fixed: maximized windows, root password; SwayFX mandatory
- Maximize (#32): a maximized window fills the screen below the bar, without
  gaps, and the dock hides (touch the screen edge to bring it out). A single
  tiled window is no longer treated as maximized already: its button maximizes.
- `su -` (#33): both installers now set a root password; Calamares uses the
  user's own by default. On an installed system: `sudo passwd root`.
- SwayFX is now the mandatory `swayfx` package, protected against removal.

### New: compositor switch, rounder Liquid Glass
- Settings > Compositor switches between SwayFX (default) and Debian's stock
  Sway, per user, from the next login on. Stock Sway has no blur, rounded
  windows, shadows or title bar buttons.
- Liquid Glass: rounder corners (14 / 20 / 26 px for performance / balanced /
  rich, was 8 / 12 / 16), capsule-shaped bar items, controls rounded to match
  their panel, a bright rim and reflection, clearer and more colourful glass.
- If you picked a preset or an intensity before, your saved values stay; pick it
  again to get the new look.

### New: real Liquid Glass (SwayFX Enhanced)
- The mandatory compositor package is now `swayfx-enhanced`: SwayFX with a glass
  lens that refracts what is behind a panel, with colour fringes and highlights.
  It replaces the `swayfx` package; the command is still `swayfx`, and stock
  Sway is still the other choice in Settings > Compositor.
- The bar, dock, launcher, Quick Settings, overview, notifications, menus, title
  bars and the terminal are panes of that glass. The bar is one long capsule.
- Personalization > Liquid Glass > The lens has every control: shape, rim width,
  thickness, refraction, colour fringes, highlights, light direction, brightness,
  colour and grain. Presets and the intensity slider set them too; Performance
  leaves the lens off.
- Windows open, close and go fullscreen with an animation; Reduce motion turns
  it off.
- If you picked a preset or an intensity before, pick it again for the new look.
  Existing users: to make the terminal glass, add
  `include=~/.config/luxenos/glass/foot.ini` at the top of `~/.config/foot/foot.ini`.

### Debian 14
- Package lists are release-aware (live-build conditionals);
  `tools/expand-package-lists`; CI resolves trixie and (informationally) forky.
- `DISTRIBUTION=forky` requires `LUXENOS_EXPERIMENTAL_FORKY=1`. Forky
  differences: no Wine, no wlgreet (gtkgreet fallback), papers instead of
  evince, no apparmor-profiles-extra. Not built or booted.

### Security
- New root helpers, each with a polkit action (administrator password) and a
  fixed set of validated subcommands: snapshots, Android container,
  firewall (phone ports for one private network only).
- Plugins run sandboxed (bubblewrap) as the user; the assistant runs only
  whitelisted read-only diagnostics, on a click.
- Secure Boot: status/boot-chain check; opt-in signed build
  (`LUXENOS_SECURE_BOOT=1`), untested on firmware.

### New packages
`pciutils`, `usbutils`, `mokutil`, `appstream`, `gir1.2-appstream-1.0`,
`sound-theme-freedesktop`, `bubblewrap`, `network-manager-applet` +
`nm-connection-editor` (replacing the transitional `network-manager-gnome`);
forky only: `gtkgreet`, `papers`. Optional on request: `kdeconnect`.

### Known limitations
See README.md, "Known limitations": the new apps were tested by unit tests
and a headless GTK start only, not on real Sway/hardware; no ISO was built.
