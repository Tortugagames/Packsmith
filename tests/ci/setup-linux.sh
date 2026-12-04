#!/usr/bin/env bash
set -euo pipefail
if /usr/bin/python3 -c 'import tkinter' && command -v xvfb-run && command -v xauth; then
  echo 'Tk and Xvfb already available'
else
  sourcefile=$(mktemp --suffix=.list)
  trap 'rm -f "$sourcefile"' EXIT
  printf '%s\n' \
    'deb [arch=amd64 signed-by=/usr/share/keyrings/ubuntu-archive-keyring.gpg] https://archive.ubuntu.com/ubuntu noble main universe' \
    'deb [arch=amd64 signed-by=/usr/share/keyrings/ubuntu-archive-keyring.gpg] https://archive.ubuntu.com/ubuntu noble-updates main universe' \
    'deb [arch=amd64 signed-by=/usr/share/keyrings/ubuntu-archive-keyring.gpg] https://security.ubuntu.com/ubuntu noble-security main universe' > "$sourcefile"
  chmod 644 "$sourcefile"
  options=(-o "Dir::Etc::sourcelist=$sourcefile" -o Dir::Etc::sourceparts=- -o Acquire::Languages=none -o Acquire::Retries=1 -o Acquire::http::Timeout=15 -o Acquire::https::Timeout=15)
  sudo apt-get "${options[@]}" -o APT::Update::Error-Mode=any update
  sudo apt-get "${options[@]}" install -y --no-install-recommends python3-tk xvfb xauth
fi
/usr/bin/python3 -c 'import tkinter; print("Tk", tkinter.TkVersion)'
xvfb-run -a /usr/bin/python3 -c 'import tkinter; root=tkinter.Tk(); root.destroy()'
