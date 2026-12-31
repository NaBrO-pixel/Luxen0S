# LuxenOS: start the desktop when a normal user logs in on a local console.
# Sourced by /etc/profile, so it must stay POSIX sh. Installed systems normally
# use greetd to launch Sway directly; this remains a console-login fallback.
#
#   console-login fallback / live "desktop" session -> SwayFX, or the compositor
#                   chosen in Settings (~/.config/sway/config either way)
#   live USB, default                           ->  SwayFX with the installer kiosk
#                                                   config (Calamares only)
#
# Opt out: touch ~/.config/luxenos/no-autostart
# Live USB: boot with luxenos.session=desktop to get the full desktop instead
#           of the installer kiosk.
#
# Only a real console login (a login shell, whose $0 starts with "-") may start
# Sway here. greetd also sources /etc/profile -- for the greeter AND for the
# user session -- from a plain `/bin/sh -c '. /etc/profile; ...; exec CMD'`
# whose stdio is tty1. Without these guards this file exec'd a bare Sway as
# the _greetd user in place of the login screen (issue #26), and replaced the
# session greetd starts after login.

if [ -z "${WAYLAND_DISPLAY:-}" ] && [ -z "${DISPLAY:-}" ] \
    && [ -z "${GREETD_SOCK:-}" ] \
    && case "$0" in -*) true ;; *) false ;; esac \
    && [ "$(id -u)" -ne 0 ] \
    && case "$(tty 2>/dev/null || true)" in \
           /dev/tty[0-9]*|/dev/console) true ;; \
           *) false ;; \
       esac \
    && [ ! -e "${HOME:-/nonexistent}/.config/luxenos/no-autostart" ] \
    && command -v swayfx >/dev/null 2>&1; then

    export XDG_CURRENT_DESKTOP=sway XDG_SESSION_TYPE=wayland XDG_SESSION_DESKTOP=sway
    # Qt apps (polkit password prompt, pavucontrol-qt) follow the glass
    # palette that luxenos-glass writes for qt6ct.
    export QT_QPA_PLATFORMTHEME=qt6ct

    # Machines without a working GPU driver (most VMs, brand-new GPUs) only
    # have Mesa's software renderer (llvmpipe), which wlroots refuses unless
    # told otherwise -- Sway then exits and the console is all you see. Has
    # no effect when a hardware renderer is available. VMs also get the
    # software cursor.
    export WLR_RENDERER_ALLOW_SOFTWARE=1
    if command -v systemd-detect-virt >/dev/null 2>&1 && systemd-detect-virt -q --vm 2>/dev/null; then
        export WLR_NO_HARDWARE_CURSORS=1
    fi

    if grep -qw 'boot=live' /proc/cmdline 2>/dev/null \
        && ! grep -qw 'luxenos.session=desktop' /proc/cmdline 2>/dev/null \
        && [ -r /etc/luxenos-installer/kiosk-sway-config ]; then
        exec swayfx -c /etc/luxenos-installer/kiosk-sway-config
    fi
    exec "$(luxenos-compositor path 2>/dev/null || echo swayfx)"
fi
