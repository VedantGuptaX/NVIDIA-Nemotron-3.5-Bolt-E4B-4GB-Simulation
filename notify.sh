#!/usr/bin/env bash
# usage: notify.sh "message"  -> desktop popup + sound on the laptop
msg="${1:-done}"
notify-send -u normal "Nemotron lab" "$msg" 2>/dev/null
S=/usr/share/sounds/freedesktop/stereo/complete.oga
if command -v pw-play >/dev/null; then pw-play "$S" 2>/dev/null &
elif command -v paplay >/dev/null; then paplay "$S" 2>/dev/null &
elif command -v aplay >/dev/null; then aplay -q "$S" 2>/dev/null & fi
printf '\a'
