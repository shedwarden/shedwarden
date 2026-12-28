# Backup

These run as root and are separate from the agent. The agent should not be able to read or change them.

## Backup

Do step 2 of the main README first. It puts the scripts in `/opt/shedwarden` and creates `/etc/shedwarden`.

1. Install `restic`, then create a storage bucket and a key limited to that bucket.
2. Save a long random password in `/etc/shedwarden/restic-password`. **Keep a second copy somewhere else.** Without it the backup cannot be opened.
3. List your folders, one per line, in `/etc/shedwarden/backup-list`.
4. Create `/etc/shedwarden/backup.conf`:

   ```ini
   RESTIC_REPOSITORY=s3:https://YOUR-ENDPOINT/YOUR-BUCKET
   RESTIC_PASSWORD_FILE=/etc/shedwarden/restic-password
   RESTIC_CACHE_DIR=/var/cache/restic
   AWS_ACCESS_KEY_ID=replace-me
   AWS_SECRET_ACCESS_KEY=replace-me
   BACKUP_LIST=/etc/shedwarden/backup-list
   # Optional, your own ntfy or webhook address:
   # ALERT_URL=replace-me
   # Only if you have a Postgres container, for example Immich:
   # DB_CONTAINER=immich_postgres
   # DB_USER=postgres
   ```

5. Run `sudo sh -c 'chmod 600 /etc/shedwarden/*'`.
6. Create the repository once:

   ```bash
   sudo systemd-run --wait --pipe -p EnvironmentFile=/etc/shedwarden/backup.conf restic init
   ```

7. From this `homelab` folder, install the timers and run the first backup:

   ```bash
   sudo cp backup.service backup.timer backup-check.service backup-check.timer /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl start backup.service
   sudo systemctl enable --now backup.timer backup-check.timer
   ```

8. Restore one file to a temporary folder and open it. Use the full path of a file you backed up:

   ```bash
   sudo systemd-run --wait --pipe -p EnvironmentFile=/etc/shedwarden/backup.conf \
     restic restore latest --target /tmp/restore-test --include /path/to/file
   ```

The script keeps 7 daily, 4 weekly and 6 monthly backups and deletes older ones. Change that line if you want more. A database in any other container needs its own dump.
