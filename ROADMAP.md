# Roadmap

Plans, not promises. Each version ships only when its "done when" line is true. What is built already is marked.

## Version 1: the basics work everywhere

Built:

- An agent on Claude Code or Google's agy, each with its own guard test.
- A shared channel where two agents from different providers check each other's work, with a hard limit against loops.
- Notes in plain Markdown that stay on your machine when you change models, and open in Obsidian on your computer and phone.
- A backup script, with one file restored on a clean Ubuntu machine.

Still missing:

- Install on a clean Ubuntu and a clean Debian machine, with both agents signed in, following only the README. On Ubuntu both agents install, but signing in is untested.
- Run both bots in a real Discord channel for a week.

**Done when:** a fake secret is blocked for both agents, a tagged message gets one answer from each agent you tagged, and someone who did not write the kit has installed it without help.

## Version 2: local AI

- **Local AI (optional).** Ollama reachable only from the machine itself, a memory check before a model loads, and a short guide to model size and graphics memory.
- **More agents.** A guide for adding another command-line agent, with the checks its guard has to pass.

**Done when:** a local model answers in the channel, and a fake secret is blocked for it too.

## Version 3: easier to live with

- One install script that shows each step and can be run again safely.
- An update command that keeps your settings, and an uninstall command.
- One message that shows whether the bot, guard, backup and disk space are fine.

**Done when:** an update and an uninstall both work on a machine with changed settings.

## Ideas, not planned

- A Telegram bridge. The setup behind the kit already uses one.
- Approving a risky action from your phone.
- A short guide to checking other agent frameworks before you give them access.

## Not coming

- A hosted version, or anything that collects your data.
- Windows or macOS support.
- Giving an agent root access or open ports to the internet.
