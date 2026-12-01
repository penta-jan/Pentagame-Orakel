#!/usr/bin/env bash
# Lädt die Klang-App (Inhalt von klang/) per SFTP hoch, z. B. nach https://pentagame.org/orakel/.
# Wird vom Workflow .github/workflows/klang-sftp.yml aufgerufen; Zugangsdaten kommen aus Umgebungsvariablen:
#   SFTP_HOST, SFTP_USER, SFTP_PATH (Zielordner, wie das SFTP-Konto ihn sieht, z. B. /orakel)
#   SFTP_PASSWORD oder SFTP_KEY (privater SSH-Schlüssel, ganzer Text)
#   optional: SFTP_PORT (Standard 22), SFTP_KNOWN_HOSTS (Zeile(n) aus known_hosts für den Server)
# Es wird nur hochgeladen und überschrieben, nie etwas auf dem Server gelöscht.
set -euo pipefail
cd "$(dirname "$0")/.."

SFTP_PORT=${SFTP_PORT:-22}
if [ -z "${SFTP_HOST:-}" ] || [ -z "${SFTP_USER:-}" ] || [ -z "${SFTP_PATH:-}" ] ||
   { [ -z "${SFTP_PASSWORD:-}" ] && [ -z "${SFTP_KEY:-}" ]; }; then
  echo "::warning::SFTP-Zugang nicht eingerichtet (SFTP_HOST, SFTP_USER, SFTP_PATH und SFTP_PASSWORD oder SFTP_KEY fehlen). Nichts hochgeladen."
  exit 0
fi
command -v lftp >/dev/null || { sudo apt-get update -qq && sudo apt-get install -y -qq lftp >/dev/null; }

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

# Serverschlüssel: fest hinterlegt (sicherer) oder beim ersten Kontakt abgefragt
if [ -n "${SFTP_KNOWN_HOSTS:-}" ]; then
  printf '%s\n' "$SFTP_KNOWN_HOSTS" > "$tmp/known_hosts"
else
  ssh-keyscan -p "$SFTP_PORT" "$SFTP_HOST" > "$tmp/known_hosts" 2>/dev/null
  [ -s "$tmp/known_hosts" ] || { echo "::error::Server $SFTP_HOST:$SFTP_PORT antwortet nicht auf SSH."; exit 1; }
fi

ssh="ssh -a -x -o UserKnownHostsFile=$tmp/known_hosts -o StrictHostKeyChecking=yes"
if [ -n "${SFTP_KEY:-}" ]; then
  printf '%s\n' "$SFTP_KEY" | tr -d '\r' > "$tmp/key"
  chmod 600 "$tmp/key"
  ssh="$ssh -i $tmp/key -o IdentitiesOnly=yes -o BatchMode=yes"
  login=(-u "$SFTP_USER,")                    # Komma: kein Passwort, nur Schlüssel
else
  export LFTP_PASSWORD=$SFTP_PASSWORD         # nicht auf der Befehlszeile, damit es nirgends auftaucht
  login=(--env-password -u "$SFTP_USER")
fi

ziel=${SFTP_PATH%/}
# sw.js zuletzt: Erst wenn alle Dateien oben sind, holen installierte Apps die neue Fassung.
lftp "${login[@]}" -p "$SFTP_PORT" "sftp://$SFTP_HOST" <<EOF
set sftp:connect-program "$ssh"
set net:max-retries 2
set net:timeout 30
set cmd:fail-exit yes
mkdir -p -f "$ziel"
cd "$ziel"
mirror --reverse --verbose --exclude-glob vorlage.html --exclude-glob sw.js klang/ ./
put klang/sw.js -o sw.js
bye
EOF
echo "Hochgeladen nach $SFTP_HOST:$ziel"
