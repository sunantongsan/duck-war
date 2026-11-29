#!/bin/bash
set -euo pipefail
umask 022
root=/srv/duck-war-deploy
repo=https://github.com/sunantongsan/duck-war
rev=${1:-$(git ls-remote --exit-code "$repo" refs/heads/duck-war-deploy | cut -f1)}
[[ $rev =~ ^[0-9a-f]{40}$ ]]
exec 9>"$root/sync.lock"
flock 9
cd "$root"
prior=$(readlink "$root/current" || true)
if [[ -n "$prior" && $(cat "$prior/revision") == "$rev" ]]; then exit 0; fi
stage=$(mktemp -d "$root/releases/raid.XXXXXXXX")
link="$root/next-$$"
trap 'rm -f "$link"; if [[ $(readlink "$root/current" || true) != "$stage" ]]; then rm -rf "$stage"; fi' EXIT
chmod 755 "$stage"
mkdir -p "$stage"/{vps,functions/engine}
for file in vps/{server,store,verify}.cjs functions/{game,bots}.js src/{02-data,03-home,04-battle}.js; do
  target=$file
  if [[ $file == src/* ]]; then target=functions/engine/${file#src/}; fi
  curl --proto '=https' -fsSL --retry 3 --max-time 60 "https://raw.githubusercontent.com/sunantongsan/duck-war/$rev/$file" -o "$stage/$target"
done
printf '%s\n' "$rev" > "$stage/revision"
/opt/duck-war-runtime/bin/node -e 'require(process.argv[1])' "$stage/vps/server.cjs"
ln -s "$stage" "$link"
mv -Tf "$link" "$root/current"
if sudo -n /usr/bin/systemctl restart duck-war.service && curl -fsS --retry 12 --retry-delay 1 --retry-connrefused http://127.0.0.1:17843/duck-war/v1/health | /usr/bin/python3 -c 'import json,sys; assert json.load(sys.stdin)["revision"]==sys.argv[1]' "$rev"; then exit 0; fi
if [[ -n "$prior" ]]; then
  ln -s "$prior" "$link"
  mv -Tf "$link" "$root/current"
  sudo -n /usr/bin/systemctl restart duck-war.service
fi
exit 1
