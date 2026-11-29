#!/bin/bash
set -euo pipefail
rev=${1:?Pass a tested Git commit}
[[ $EUID == 0 && $rev =~ ^[0-9a-f]{40}$ && $(uname -m) == x86_64 ]]
base=https://raw.githubusercontent.com/sunantongsan/duck-war/$rev/vps
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
nodever=v24.22.3
install -d -m 755 /opt/duck-war-runtime/bin
if [[ $(/opt/duck-war-runtime/bin/node -v 2>/dev/null || true) != "$nodever" ]]; then
  curl -fsSL --retry 3 "https://nodejs.org/dist/$nodever/node-$nodever-linux-x64.tar.xz" -o "$tmp/node.tar.xz"
  echo "4f2b175a6d53a5c617a80dba2676238a0688cef28c6da4eba35c7d844e66fcfb  $tmp/node.tar.xz" | sha256sum -c -
  tar -xJf "$tmp/node.tar.xz" -C "$tmp" "node-$nodever-linux-x64/bin/node"
  install -m 755 "$tmp/node-$nodever-linux-x64/bin/node" /opt/duck-war-runtime/bin/node
fi
id duck-war-deploy >/dev/null 2>&1 || useradd --system --home-dir /srv/duck-war-deploy --shell /usr/sbin/nologin duck-war-deploy
install -d -o duck-war-deploy -g duck-war-deploy -m 755 /srv/duck-war-deploy{,/releases}
for f in sync.sh duck-war.service; do curl -fsSL --retry 3 "$base/$f" -o "$tmp/$f"; done
install -m 755 "$tmp/sync.sh" /usr/local/bin/duck-war-sync
install -m 644 "$tmp/duck-war.service" /etc/systemd/system/duck-war.service
echo 'duck-war-deploy ALL=(root) NOPASSWD: /usr/bin/systemctl restart duck-war.service' > "$tmp/sudoers"
visudo -cf "$tmp/sudoers"
install -m 440 "$tmp/sudoers" /etc/sudoers.d/duck-war-deploy
cat > /etc/systemd/system/duck-war-sync.service <<'UNIT'
[Unit]
Description=Fetch verified Duck War release
After=network-online.target
[Service]
Type=oneshot
User=duck-war-deploy
ExecStart=/usr/local/bin/duck-war-sync
TimeoutStartSec=10min
UNIT
cat > /etc/systemd/system/duck-war-sync.timer <<'UNIT'
[Unit]
Description=Check published Duck War release
[Timer]
OnBootSec=2min
OnUnitActiveSec=3min
[Install]
WantedBy=timers.target
UNIT
systemctl daemon-reload
runuser -u duck-war-deploy -- /usr/local/bin/duck-war-sync "$rev"
systemctl enable --now duck-war.service duck-war-sync.timer
cfg=/etc/caddy/Caddyfile
if ! grep -Fq 'handle /duck-war/v1/* {' "$cfg"; then
  python3 - "$cfg" "$tmp/Caddyfile" <<'PY'
import pathlib,sys
p=pathlib.Path(sys.argv[1]).read_text()
site='game.guardscan.xyz {\n'
if p.count(site)!=1: sys.exit('Expected exactly one game.guardscan.xyz site')
pathlib.Path(sys.argv[2]).write_text(p.replace(site,site+'\thandle /duck-war/v1/* {\n\t\treverse_proxy 127.0.0.1:17843\n\t}\n'))
PY
  caddy validate --adapter caddyfile --config "$tmp/Caddyfile"
  backup=/root/duck-war-Caddyfile-$(date +%s)
  install -m 600 "$cfg" "$backup"
  cat "$tmp/Caddyfile" > "$cfg"
  if ! systemctl reload caddy; then cat "$backup" > "$cfg"; systemctl reload caddy; exit 1; fi
fi
curl -fsS --retry 5 --retry-delay 1 https://game.guardscan.xyz/duck-war/v1/health
