# Code review findings for LuxenOS

Static review of build, install, and login-path correctness. Status as of the
latest review pass.

## Fixed

1. **Calamares cleanup job could fail the install** - `enable-greetd.sh` was
   committed without the executable bit, and the `shellprocess` job runs it by
   path, so it died with "Permission denied" after the real work was done.
   Now mode 755; hook 0250 chmods everything in `/usr/libexec/luxenos/`, and
   `tools/validate-release-tree` checks the bit.
2. **greetd's Sway had no software-renderer fallback** - `/etc/profile.d` is not
   sourced by greetd, so on llvmpipe-only machines (most VMs) the greeter never
   appeared. greetd and wlgreet now start Sway through
   `/usr/local/bin/luxenos-sway-session`, which sets `WLR_RENDERER_ALLOW_SOFTWARE`
   (and the software cursor in VMs) and prefers the bundled SwayFX.
3. **Auto-update timer ran twice a day** - `OnCalendar=daily` and
   `OnCalendar=*-*-* 02:00:00` are two separate triggers (00:00 and 02:00).
   Only the 02:00 one is kept.
4. **Dead cron fallback in hook 0300** - it only ran when `/etc/cron.d` did not
   exist, then tried to write into it. Removed (systemd is the only init).
5. **Validator gaps** - hook 0200-build-swayfx was never checked, the bash
   updater scripts were only parsed with `sh -n`, and nothing asserted the
   greetd wiring. All covered now.
6. Stale comments in `calamares/settings.conf` (claimed no display manager) and
   `profile.d/luxenos-session.sh` (dangling comment fragment).
7. **Auto-update ran at every boot** - the timer had
   `Requires=luxenos-auto-update.service`, which starts the service whenever
   the timer starts. Removed (the validator rejects it).
8. **`luxenos-updater` ignored `updater.conf`** - firmware/Waydroid/Flatpak
   toggles, backup settings and AC-only were never read. It now parses them;
   apt failures are detected (pipelines returned `tee`'s status), upgrades use
   `--with-new-pkgs` so new kernel packages are not held back, the
   "security only" step (a no-op `apt-get install --only-upgrade`) now runs
   `unattended-upgrade`, and `fwupdmgr` no longer waits for a prompt.
9. **`luxenos-update-settings`** - `AUTO_UPDATE_TIME` never reached the timer
   (now a drop-in), and pressing Enter at "Enable automatic updates?" in
   `configure` disabled them.
10. **Traditional installs never enabled greetd** - preseed's `late_command`
    now runs `enable-greetd.sh` as Calamares does.
11. **No wallpaper** - `swaybg` (only a Recommends of sway) was missing from the
    package lists; `flatpak` and `fwupd`, used by hooks/updater/health check,
    were missing too.
12. **Android apps had no network** - ufw's deny-incoming / DROP-forward
    blocked Waydroid's DHCP, DNS and NAT on `waydroid0`; hook 0200 allows them.
13. **Power profile never applied** - `sudo -n tlp` has no sudoers rule. Now a
    polkit action (`org.luxenos.power.profile`, active session, no password)
    runs `luxenos-power-profile-root`, which accepts only `bat|ac|start`. The
    Waybar module also listens for the refresh signal now.
14. Smaller: installer error dialog's "Retry" just exited and showed literal
    `\n`; `luxenos-setup-android` hung on the foreground
    `waydroid session start`; Print took two separate screenshots; the
    validator parsed bash scripts with `sh -n`.

15. **Live boot showed a login screen instead of the installer** - Debian's
    greetd package enables greetd.service on install, and its unit
    `Conflicts=getty@tty1.service`, so it replaced the tty1 autologin that
    starts the Calamares kiosk. Hook 0150 now disables it in the image;
    `enable-greetd.sh` enables it on the installed system.
16. **Invisible LUKS passphrase prompt** - the Plymouth script theme never
    drew password/question prompts (nor its "spinner"). Encrypted installs
    would have waited at a blank screen. Rewritten with prompt, message and
    spinner callbacks.
17. **Waybar icons were empty strings** (battery, volume, Wi-Fi, Ethernet) and
    the CSS asked for "Font Awesome 6", but trixie ships Font Awesome 4.7.
    Restored as `\u` escapes with 4.7 code points; "FontAwesome" added.
18. **CI** - `validate.yml` triggered on `Dev`, so pushes to `dev` were never
    validated; `draft-release.yml` failed for every image under 2 GiB (it
    split it and then required `REASSEMBLE.md`); `build-iso.yml` ran the
    artifact validation step twice; the release token now falls back to the
    job token when `RELEASE_PAT` is not set.
19. **SwayFX build tools shipped in the image** - compilers, git and ~30 -dev
    packages stayed installed. Hook 0200 pins the runtime libraries the
    binaries link against, purges the build-only packages, and fails the build
    if SwayFX then misses a library.
20. **Updater rollback** - restored the wrong backup (list numbered oldest
    first, selection newest first) and restored `/etc/passwd`, `shadow`,
    `group` and the machine-id. Both fixed; the root filesystem check now reads
    the ext4 error state with `tune2fs` instead of `e2fsck -n` on a mounted
    filesystem; SC2155 warnings fixed.
21. Smaller: Calamares slideshow never advanced (`presentation.timer` does
    not exist) and its support/release links pointed at `example.invalid`;
    GRUB theme referenced missing `select_*.png`; `GLASS_SHEEN=no` also
    removed drop shadows; an explicit `GLASS_ENABLE` now beats
    `GLASS_INTENSITY=0`; `luxenos-lock` mis-shifted arguments on blank style
    lines; `luxenos-greeter` leaked its fallback temp directory; a misleading
    `username=` comment in hook 0150.
22. **Installed system skipped the login screen and sat on a bare Sway (#26)** -
    greetd runs every session, the greeter included, as
    `/bin/sh -c '. /etc/profile; ...; exec CMD'` with tty1 as its terminal
    (`source_profile` defaults to true). `profile.d/luxenos-session.sh` took
    that for a console login and `exec`ed a stock Sway as `_greetd` before
    the greeter command ever ran. It now acts only in a login shell (`$0`
    starting with `-`) and never with `GREETD_SOCK` set. Behind it,
    `luxenos-greeter` ran `wlgreet` by name, but Debian installs it in
    `/usr/sbin`, which is not on `_greetd`'s PATH; it now uses the full path.
    The validator exercises both greetd cases and the console login.
23. **Login screen still never appeared, boot looked nothing like Debian (#16)** -
    item 22 used the full path only to *run* wlgreet; the check before it was
    still `command -v wlgreet`, which fails on `_greetd`'s PATH, so the script
    logged "no greeter installed" and quit in a loop. Debian's greetd unit
    conflicts with tty7's getty only (not tty1's, as item 15 says), so a
    drop-in now covers tty1. The GRUB theme used `:` inside components; GRUB
    rejected it and showed the text menu. GRUB and Plymouth now use Debian 13's
    artwork with glass panels.
24. **No window buttons (#30)** - Sway has none. `titlebar-buttons.patch` adds
    minimize, maximize/restore and close to SwayFX's title bars and answers the
    same requests from apps that draw their own header bar.
25. **Black bars in VMs (#31)** - wlroots reads a display's modes only when it
    is connected, so it ignored the new size sent when the VM window changes.
    `luxenos-display-fit` applies it.
26. **Maximized windows stopped above the dock (#32)** - the title bar patch
    sized them to the workspace, which excludes gaps and the dock's space, and
    a lone tiled window already showed "restore down". Maximized windows now
    fill the usable area and SwayFX reports `maximized` over IPC; the dock on
    that monitor gives up its space and hides at the edge.
27. **`su -` always failed (#33)** - Debian's Calamares settings and our preseed
    left root without a password. `users.conf` now sets one (the user's own by
    default); the Debian installer asks for one. sudo is unchanged.
28. **SwayFX was an untracked copy in /usr/local next to stock Sway** - it is
    now a protected `swayfx` package (`/usr/bin/swayfx`). Stock Sway stays
    installed as the other choice in Settings > Compositor.
29. **A hidden dock could not be brought back** - `DOCK_AUTOHIDE=yes` left a
    fully transparent handle, for which GTK may attach no buffer: the dock was
    not on screen and never felt the pointer. The handle now has a faint fill
    and reaches the screen edge. `tools/window-button-test` covers it.
30. **Slow programs lost the maximized state** - a client that answered an old
    size after the dock had made way shrank its window again. Maximized windows
    now ignore outdated client sizes.
31. **A busy SwayFX was taken for stock Sway** - `luxenos-glass` treated an IPC
    timeout during login as "no effects". It now looks at the process that owns
    the IPC socket. The dock likewise keeps its state and asks again.
32. **"Liquid glass" was only blur and a painted sheen** - SwayFX cannot refract.
    The mandatory package is now `swayfx-enhanced`, and `luxenos-glass` drives
    all of its Liquid Glass commands (`GLASS_LIQUID*`).
33. **SwayFX Enhanced as published needed fixes** - its lens bent light along
    rays from the panel's centre, so bars and title bars had almost none;
    refracted rims kept showing old content; blur was drawn over the refraction;
    windows froze half way through their opening animation unless the config set
    `animation_duration_ms`. Fixed in our two patches.

## Already resolved earlier (original findings)

- greetd enablement: done with `systemctl --root=/ enable` plus verification
  (starting a service inside the install chroot is not possible).
- tty1-only autostart: the console-login fallback now accepts any local VT.
- Live-access username: validated against the configured live user.
- ISO artifact validation: `build-iso.yml` checks the ISO and checksums before upload.
- README no longer says "Don't use".

## Still open

- Installer-to-installed-system handoff (live -> Calamares -> greetd) has never
  been exercised in a real install; add a QEMU smoke test in CI.
