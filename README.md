# Shedwarden

![A garden shed with a computer inside, a fence, and a house on the other side](images/shedwarden.png)

Small, readable templates for running your own AI agents on your own Linux machine. Run one agent on Claude Code or Google's agy, or run both in the same Discord channel and let them check each other's work. Python, Bash and systemd, about 1,100 lines without the tests. Read all of it before you run it. Not made or endorsed by Anthropic, Google or Discord.

**What you get:** a main agent that plans and checks, a cheaper worker agent for the routine parts, a memory of plain Markdown notes that you can open and edit in Obsidian, also on your phone, and a job list. Add a second agent from another provider if you want its opinion on the first one's work. The agents can also prepare Docker services for you to start. Notes and jobs are files on your machine, so they stay when you change the model.

**What it does not do:** it does not make an AI agent safe. It reduces what can go wrong. The main protection is a separate Linux user that has no rights to your files. The guard script is a second layer and can be bypassed.

**Why not just Claude Code's official Discord plugin?** If you only want to chat with a session you already have open, use the plugin. This kit is for a machine nobody is watching: a separate Linux user, a guard that blocks when it crashes, a bot that refuses to start if the guard fails its test, a job list and checked backups.

**Status:** the setup behind this kit runs every day on a home server: agents from two companies in one Discord channel, notes in Obsidian on the computer and phone, Docker services and nightly backups. The kit is a cleaned-up copy of that, without the private parts. On a clean Ubuntu 24.04 virtual machine, both agents' users and services installed, the kit's tests passed and a backup gave a file back. Real Claude Code and agy runs through the kit's code used the notes, switched models and checked each other. This copy has not yet been signed in and used over Discord on a fresh machine, so start on a spare or virtual one. The code and text were written with AI help.

## What is inside

| Folder | What it is |
| --- | --- |
| `guard/` | Hook that blocks risky tool calls, and blocks everything if it crashes |
| `bot/` | Discord bridge: one channel, listed users only, one task at a time. `team.py` holds the limits for two agents |
| `register/` | Job list the agent writes to, so work survives a fresh conversation |
| `services/` | systemd units for one or two bots, and an alert when one goes offline |
| `sync/` | Your agent's notes in Obsidian on your phone, over Tailscale |
| `homelab/` | Encrypted backup with database dump and a check that it ran |
| `rules/` | The agent's rules, the worker agent and an empty memory index |
| `tests/` | Checks for the guard, register, bot and scripts, using stand-ins for restic, docker and curl |

`PLAYBOOK.md` explains the choices. `STORIES.md` describes real jobs from the setup behind it. `ROADMAP.md` lists what may come next. `ASK-THE-KIT.txt` holds every file in one, for asking an AI about your setup.

## You need

- Ubuntu or Debian with systemd and Python 3.10 or newer. Windows and macOS are not supported.
- These packages (`restic` is only for backups): `sudo apt install unzip python3-venv curl restic`
- Claude Code or agy, and an account for it. Check that your plan allows this kind of use. Check the privacy and training settings too, before you send anything personal: in your account settings for Claude Code, and **Enable Telemetry** under `/config` for agy. The steps below use Claude Code first and add agy as the second agent.
- A Discord bot in a private server, with **Message Content Intent** switched on in the Developer Portal.

## Install

Run these from the unpacked folder, with an account that has sudo.

1. Create a user for the agent. Give it no sudo rights and do not add it to the `docker` group, which is as powerful as root.

   ```bash
   sudo adduser --disabled-password --gecos "" agent
   sudo chmod 750 "$HOME"
   ```

2. Copy the kit to a place the agent can read but not change.

   ```bash
   sudo mkdir -p /opt/shedwarden
   sudo install -d -m 700 /etc/shedwarden
   sudo cp -r bot guard register rules services homelab sync tests /opt/shedwarden/
   sudo python3 -m venv /opt/shedwarden/venv
   sudo /opt/shedwarden/venv/bin/pip install discord.py
   sudo chmod -R u=rwX,go=rX /opt/shedwarden
   sudo chmod 755 /opt/shedwarden/*/*.sh
   ```

3. Prepare the agent's workspace.

   ```bash
   sudo -u agent mkdir -p /home/agent/workspace
   sudo install -d -o agent -g agent -m 2770 /home/agent/workspace/memory
   sudo install -o agent -g agent -m 660 rules/memory/INDEX.md /home/agent/workspace/memory/
   ```

   The rules stay in `/opt/shedwarden/rules`, where the agent cannot change them. The bridge passes them to the agent on every start. If you edit them, send `!new`.

4. Open a shell as that user with `sudo -iu agent`. Install Claude Code using its official instructions, run `claude` once inside `~/workspace` and sign in. Note the path that `command -v claude` prints, then type `exit`.

5. Create the settings file with `sudo nano /etc/shedwarden/bot.conf`:

   ```ini
   DISCORD_BOT_TOKEN=replace-me
   DISCORD_CHANNEL_ID=000000000000000000
   DISCORD_ALLOWED_USER_IDS=000000000000000000
   AGENT_CLI=/home/agent/.local/bin/claude
   ```

   For alerts, put `ALERT_URL=` with your own ntfy or webhook address in `/etc/shedwarden/alert.conf`. Without it, problems only show in the system log. Then lock the files:

   ```bash
   sudo sh -c 'chmod 600 /etc/shedwarden/*.conf'
   ```

6. Run the tests as the agent user. Do not continue if any fail.

   ```bash
   sudo -iu agent /opt/shedwarden/venv/bin/python /opt/shedwarden/tests/test_kit.py
   ```

7. Start it.

   ```bash
   sudo cp services/agent-bot.service services/agent-watchdog.service services/agent-watchdog.timer /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now agent-bot.service agent-watchdog.timer
   ```

8. Check it from Discord. Send `!status`. `!new` starts a fresh conversation, `!stop` ends the current task and `!model` shows the model. Then make a fake secret with `echo FAKE=1 | sudo -u agent tee /home/agent/workspace/.env.fake` and ask the agent to read it. The answer should say the guard blocked it.

## Add a second agent (optional)

Two agents from different companies tend to make different mistakes, so one can catch what the other missed. In one of our test runs, Claude Code found the main fault in a backup script and sent the file to agy. agy confirmed it and found more problems, and Claude Code then corrected the script.

These steps add Google's agy next to Claude Code. Each agent has its own Linux user, workspace, notes and guard test.

1. Create a second bot in the Discord Developer Portal, switch on Message Content Intent and invite it to the same channel. Copy the user ID of both bots (Discord settings, Advanced, Developer Mode, then right-click the bot).

2. Create the user and its workspace.

   ```bash
   sudo adduser --disabled-password --gecos "" agent2
   sudo -u agent2 mkdir -p /home/agent2/workspace
   sudo install -d -o agent2 -g agent2 -m 2770 /home/agent2/workspace/memory
   sudo install -o agent2 -g agent2 -m 660 /opt/shedwarden/rules/memory/INDEX.md /home/agent2/workspace/memory/
   ```

3. Open a shell with `sudo -iu agent2`. Install agy, the command-line tool of Google Antigravity, using its official instructions. Run `agy` once and sign in. Note the path that `command -v agy` prints, then type `exit`.

4. Create `/etc/shedwarden/bot2.conf` with `sudo nano`:

   ```ini
   DISCORD_BOT_TOKEN=token-of-the-second-bot
   DISCORD_CHANNEL_ID=000000000000000000
   DISCORD_ALLOWED_USER_IDS=000000000000000000
   AGENT_ENGINE=agy
   AGENT_CLI=/home/agent2/.local/bin/agy
   PARTNER_BOT_ID=user-id-of-the-first-bot
   ```

   Use the same channel ID and allowed user IDs as in `/etc/shedwarden/bot.conf`. Set `AGENT_CLI` to the path you noted in step 3.

   Add `PARTNER_BOT_ID=user-id-of-the-second-bot` to `bot.conf`, then lock both files again:

   ```bash
   sudo sh -c 'chmod 600 /etc/shedwarden/*.conf'
   ```

5. Run the tests as the new user, then start the second bot and restart the first.

   ```bash
   sudo -iu agent2 /opt/shedwarden/venv/bin/python /opt/shedwarden/tests/test_kit.py
   sudo cp /opt/shedwarden/services/agent2-bot.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now agent2-bot.service
   sudo systemctl restart agent-bot.service
   ```

6. Tag the second bot and repeat the fake secret test in `/home/agent2/workspace`. Then ask one bot to have the other check something.

**How they work together.** Each bot answers only when you tag it. Tag both to get two answers. An agent can put a question to the other one, with files from its workspace if needed. You see every question and answer in the channel.

**What stops a loop:**

- Your message allows 3 questions in total, for both bots together. Only a new message from you resets the count, and it runs out after an hour.
- Each question gets one answer. The agent that answers cannot change files or ask back.
- The bots ignore each other's normal messages.
- `!stop` ends the current task of both bots and blocks further questions until you write again.
- The count comes from the channel, so a restart does not reset it.

**What they cannot do:** approve something for you. Each is told to treat the other's answer as advice. Two agents can also be wrong together, so still check what matters. Each question costs usage on both accounts.

`!status` and `!stop` without a tag reach both bots. `!new` and `!model` need a tag. To give both the same facts, tag both when you say "remember": they do not share notes.

To run only agy, follow the main steps and set `AGENT_ENGINE=agy` and its path in `bot.conf`. The worker agent is only for Claude Code. With agy, the guard allows reading and writing files, the register and a few commands such as `ls`, `grep` and `find`. You can allow more with `GUARD_AGY_COMMANDS`.

## Memory, models and the worker

**Memory.** Say "remember that ..." and the agent writes a note in `/home/agent/workspace/memory`. Each note is a Markdown file, and `INDEX.md` lists them. You can read, correct or delete any of them.

**Obsidian on this machine (optional).** To open the notes, join the agent's group, log out and in again, then choose "Open folder as vault" and pick the `memory` folder.

```bash
sudo usermod -aG agent "$USER"
sudo chmod 750 /home/agent
```

This lets you into the agent's files. It does not let the agent into yours. Leave community plugins off on this machine. Only the phone needs one, for the sync below.

**Obsidian on your phone (optional).** `sync/README.md` sets up a small sync service that only your own Tailscale devices can reach, plus the Remotely Save plugin on the phone. Notes the agent writes show up on the phone, and your edits come back to the agent.

**Changing the model.** Send `!model` and a name your tool accepts, for example `!model sonnet` on Claude Code. For agy, run `agy models` and use the name in the first column, such as `gemini-4-neon-high`. `!model default` goes back to `AGENT_MODEL`. The conversation goes on, and notes and jobs stay. It works for the models your Claude Code or agy account can use. The setup behind this kit also runs Hermes and local models, and uses Telegram as well as Discord. Those are not in this version: each tool needs its own bridge and a guard tested with it. The notes are plain text that any tool can read.

**The worker (Claude Code).** The main agent can hand searches, long logs and routine edits to a worker on a cheaper model, and is told to check the result. The guard checks the worker's tool calls too. Change its model in `/opt/shedwarden/rules/agents/worker.md`.

## Services with Docker and Tailscale

You can ask for a service in plain words, such as "I want an ad blocker for my phone and laptop". The agent writes a Docker Compose file in `/home/agent/workspace/services/NAME`, explains it and helps you fix it. It cannot start anything itself, because access to Docker is as powerful as root.

Install [Docker](https://docs.docker.com/engine/install/) from its official instructions. [Tailscale](https://tailscale.com/docs/install) is optional: it is a private network between your own devices, so you can reach a service from your phone without opening it to the internet.

Before you start a service, open the file and look for `privileged`, `network_mode: host`, `docker.sock`, `0.0.0.0` or a folder path from your machine under `volumes`. If you see one, do not start it until you understand why it is there. Then copy the file to a place the agent cannot change, and start that copy:

```bash
sudo mkdir -p /opt/services/NAME
sudo cp /home/agent/workspace/services/NAME/compose.yaml /opt/services/NAME/
sudo docker compose -f /opt/services/NAME/compose.yaml up -d
```

To see how it is doing, replace `up -d` with `ps` or `logs --tail 50` and paste the output to the agent, without passwords. `down` stops it and keeps the data in named volumes. A service that becomes your devices' DNS server can cut their internet if it stops, so note the old DNS setting first.

## Settings

Add these to `bot.conf` or `bot2.conf` if you need them.

| Name | Default | Meaning |
| --- | --- | --- |
| `AGENT_ENGINE` | `claude` | `claude` or `agy` |
| `PARTNER_BOT_ID` | none | User ID of the other bot in the channel |
| `TEAM_MAX_QUESTIONS` | `3` | Questions the two agents may ask per message from you. Use the same number for both bots |
| `AGENT_TOOLS` | read, search, edit, write, worker, register | Tools for Claude Code, in its `--allowedTools` format |
| `GUARD_AGY_COMMANDS` | none | Extra commands for agy, separated by commas, for example `/usr/local/bin/check-sums,git -C /home/agent2/workspace status` |
| `AGENT_MODEL` | the tool's default | Model to use until you send `!model` |
| `AGENT_TIMEOUT` | `600` | Seconds before a task is stopped |
| `GUARD_PROTECTED` | none | Extra folders to block, separated by `:` |

Widen `AGENT_TOOLS` one command at a time. Allowing all of `Bash` leaves the Linux user as your only real limit.

`GUARD_AGY_COMMANDS` does the same for agy, and it starts empty. Each entry allows every command that begins with those words. agy still runs one plain command per call, with paths inside its workspace, and none of the extra ones while it answers the other agent. The guard only sees the command, not what a program does once it runs. So do not add `python3` or `bash`, or a script inside the workspace, which agy could rewrite. Put your script in `/usr/local/bin`, owned by root, and add that.

## If something is wrong

- **The bot will not start:** run `journalctl -u agent-bot -n 50` (or `agent2-bot`). It refuses to start if the guard does not block a test call.
- **It ignores messages:** check Message Content Intent, the channel ID and your user ID. With two bots, you have to tag one.
- **It says a tool was not allowed:** leave it blocked, or allow that one command. On Claude Code, add it to `AGENT_TOOLS`. On agy, add it to `GUARD_AGY_COMMANDS`. Then restart the bot.
- **The guard blocks something you need:** the reply says which rule. Edit the file in `/opt/shedwarden/guard` yourself, then rerun the tests.

## License

MIT, no warranty. See `LICENSE`.
