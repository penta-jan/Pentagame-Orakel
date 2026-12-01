#!/usr/bin/env bash
# Lädt die Klang-App (Inhalt von klang/) per SFTP hoch, z. B. nach https://pentagame.org/orakel/.
# Wird vom Workflow .github/workflows/klang-sftp.yml aufgerufen; Zugangsdaten kommen aus Umgebungsvariablen:
#   SFTP_HOST, SFTP_USER, SFTP_PATH (Zielordner, wie das SFTP-Konto ihn sieht, z. B. /orakel)
#   SFTP_PASSWORD oder SFTP_KEY (privater SSH-Schlüssel, ganzer Text)
#   optional: SFTP_PORT (Standard 22), SFTP_KNOWN_HOSTS (Zeile(n) aus known_hosts für den Server)
# Es wird nur hochgeladen und überschrieben, nie etwas auf dem Server gelöscht.
set -euo pipefail
cd "$(dirname "$0")/.."

fehler(){ echo "::error::$*"; exit 1; }
trim(){ local s=$1; s=${s#"${s%%[![:space:]]*}"}; printf '%s' "${s%"${s##*[![:space:]]}"}"; }

if [ -z "${SFTP_HOST:-}" ] || [ -z "${SFTP_USER:-}" ] || [ -z "${SFTP_PATH:-}" ] ||
   { [ -z "${SFTP_PASSWORD:-}" ] && [ -z "${SFTP_KEY:-}" ]; }; then
  echo "::warning::SFTP-Zugang nicht eingerichtet (SFTP_HOST, SFTP_USER, SFTP_PATH und SFTP_PASSWORD oder SFTP_KEY fehlen). Nichts hochgeladen."
  exit 0
fi

# Servername so nehmen, wie er oft notiert wird: „sftp://name“, „user@name“, „name:2222“, „name/pfad“, mit Leerzeichen
host=$(trim "$SFTP_HOST"); host=${host#*://}; host=${host#*@}; host=${host%%/*}
SFTP_PORT=$(trim "${SFTP_PORT:-}")
if [[ $host =~ ^(.+):([0-9]+)$ ]]; then host=${BASH_REMATCH[1]}; SFTP_PORT=${SFTP_PORT:-${BASH_REMATCH[2]}}; fi
SFTP_PORT=${SFTP_PORT:-22}
SFTP_HOST=$host; SFTP_USER=$(trim "$SFTP_USER"); SFTP_PATH=$(trim "$SFTP_PATH")
[[ $SFTP_PORT =~ ^[0-9]+$ ]] || fehler "SFTP_PORT ist keine Zahl."
echo "Ziel: Port $SFTP_PORT (Server, Benutzer und Ordner stehen in den Secrets und erscheinen im Protokoll als ***)"

command -v lftp >/dev/null || { sudo apt-get update -qq && sudo apt-get install -y -qq lftp >/dev/null; }

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

# Schritt für Schritt prüfen, damit ein Fehler sagt, woran es liegt
echo "1/4 Servername auflösen …"
getent hosts "$SFTP_HOST" >/dev/null ||
  fehler "Servername aus SFTP_HOST nicht gefunden. Bitte genau so eintragen, wie er im SFTP-Programm als Server/Host steht, ohne „sftp://“ und ohne Pfad."
echo "2/4 Verbindung zu Port $SFTP_PORT …"
timeout 15 bash -c 'exec 3<>"/dev/tcp/$0/$1"' "$SFTP_HOST" "$SFTP_PORT" 2>/dev/null ||
  fehler "Server antwortet nicht auf Port $SFTP_PORT. Stimmt der Port (SFTP_PORT, Standard 22)? Manche Anbieter erlauben SFTP nur aus bestimmten Ländern oder Netzen; GitHub läuft in Rechenzentren in den USA."

# Serverschlüssel: fest hinterlegt (sicherer) oder beim ersten Kontakt abgefragt
echo "3/4 Serverschlüssel …"
if [ -n "${SFTP_KNOWN_HOSTS:-}" ]; then
  printf '%s\n' "$SFTP_KNOWN_HOSTS" > "$tmp/known_hosts"
else
  ssh-keyscan -T 15 -p "$SFTP_PORT" "$SFTP_HOST" > "$tmp/known_hosts" 2>"$tmp/keyscan.log" || true
  [ -s "$tmp/known_hosts" ] || { sed 's/^/  /' "$tmp/keyscan.log"; fehler "Am Port $SFTP_PORT antwortet kein SSH/SFTP-Dienst (vielleicht FTP statt SFTP, oder ein anderer Port)."; }
fi
echo "4/4 Anmelden und hochladen …"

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
# „/“ oder „.“: direkt in den Ordner, in dem das SFTP-Konto nach dem Anmelden startet
# (z. B. bei einem Zugang, der auf genau einen Ordner beschränkt ist)
[ -z "$ziel" ] || [ "$ziel" = "." ] && ziel=.

# Nur anzeigen (Workflow-Option „Nur Ordner anzeigen“): Ordner und Dateien der obersten zwei Ebenen,
# um herauszufinden, in welchem Ordner die Website liegt. Lädt nichts hoch und ändert nichts.
if [ "${SFTP_NUR_ANZEIGEN:-}" = "true" ]; then
  echo "Ordner und Dateien ab dem Startordner, zwei Ebenen tief (Ordner enden mit /):"
  lftp "${login[@]}" -p "$SFTP_PORT" "sftp://$SFTP_HOST" <<EOF || fehler "Anmelden fehlgeschlagen (Meldung in der Zeile darüber)."
set sftp:connect-program "$ssh"
set net:max-retries 2
set net:timeout 30
find --maxdepth=3 .
bye
EOF
  exit 0
fi
# sw.js zuletzt: Erst wenn alle Dateien oben sind, holen installierte Apps die neue Fassung.
lftp "${login[@]}" -p "$SFTP_PORT" "sftp://$SFTP_HOST" <<EOF ||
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
  fehler "Anmelden oder Hochladen fehlgeschlagen (Meldung in der Zeile darüber). Bei „Login incorrect“: SFTP_USER und SFTP_PASSWORD bzw. SFTP_KEY prüfen. Bei „No such file“ oder „Permission denied“: SFTP_PATH prüfen."
echo "Hochgeladen nach $SFTP_HOST:$ziel"
