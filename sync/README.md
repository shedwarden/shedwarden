# Notes on your phone

This opens the agent's notes in Obsidian on your phone or another computer, and brings your edits back. It has two parts: a small sync service on your machine (rclone, in Docker) that only your Tailscale network can reach, and the Remotely Save plugin in Obsidian.

Do the main README first. You also need [Docker](https://docs.docker.com/engine/install/) and [Tailscale](https://tailscale.com/docs/install) on the machine, and Tailscale on the phone, signed in to the same account.

## On the machine

1. Create the settings file. This also makes a random password. Running it again makes a new one.

   ```bash
   TS_IP=$(tailscale ip -4) && [ -n "$TS_IP" ] || echo "STOP: Tailscale is not connected"
   sudo sh -c 'umask 077; cat > /etc/shedwarden/sync.env' <<EOF
   SYNC_ADDR=$TS_IP:8385
   SYNC_UID=$(id -u agent)
   SYNC_GID=$(id -g agent)
   RCLONE_USER=notes
   RCLONE_PASS=$(openssl rand -hex 16)
   EOF
   ```

   If you see STOP, connect Tailscale and run it again. The service also refuses to start on any address that is not a Tailscale one.

2. Start the service.

   ```bash
   sudo docker compose --env-file /etc/shedwarden/sync.env -f /opt/shedwarden/sync/compose.yaml up -d
   ```

3. Show the address and password you need on the phone.

   ```bash
   sudo cat /etc/shedwarden/sync.env
   ```

## On the phone

1. Install Obsidian and create a new, empty vault called `memory`. The name has to match, because the plugin looks for a folder with the name of the vault.
2. In Settings, Community plugins, install **Remotely Save** and enable it.
3. In its settings choose **WebDAV**. The address is `http://` followed by `SYNC_ADDR`, for example `http://YOUR-TAILSCALE-IP:8385`. Fill in the user and password, then press **Check**.
4. Run the first sync. When the notes appear, switch on the automatic sync, for example every 5 minutes and at startup. Leave the option to sync the config folder off.

If **Check** cannot connect and the machine uses the `ufw` firewall, allow this port for Tailscale only: `sudo ufw allow in on tailscale0 to any port 8385 proto tcp`.

On another computer, do the same. On the machine itself, leave community plugins off and open the folder directly, as the main README describes.

## Good to know

- The address starts with `http://`, but Tailscale encrypts the traffic between your devices. Never put your normal network address or `0.0.0.0` in `SYNC_ADDR`.
- The service sees only the notes folder. It runs as the agent's user, so the agent may be able to read its password. Use that password nowhere else.
- Anyone who can edit the notes can influence the agent. Remove a lost phone from Tailscale and run step 1 and 2 again.
- Do not edit the same note on two devices at once. One of the two versions can be lost.
- Sync is not a backup: a deleted note is deleted everywhere. Add the notes folder to `/etc/shedwarden/backup-list`.
- Two agents: each has its own notes. For the second, make `/etc/shedwarden/sync2.env` with the IDs of `agent2` and port 8386, and add `SYNC_NAME=shedwarden-sync2`, `SYNC_NOTES=/home/agent2/workspace/memory` and `SYNC_VAULT=memory2`. Name its vault `memory2`.

To stop it, use the command from step 2 with `down` in place of `up -d`. The notes stay.
