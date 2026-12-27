#!/usr/bin/env sh
set -eu
: "${DATABASE_URL:?DATABASE_URL is required}"
: "${BACKUP_FILE:?BACKUP_FILE is required}"
mkdir -p "$(dirname "$BACKUP_FILE")"
pg_dump --format=custom --no-owner --no-acl "$DATABASE_URL" --file "$BACKUP_FILE"
pg_restore --list "$BACKUP_FILE" >/dev/null
printf 'Backup created and archive directory validated: %s\n' "$BACKUP_FILE"
