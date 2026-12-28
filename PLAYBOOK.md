# Playbook: the choices behind Shedwarden

## How a message travels

1. You write in one private Discord channel.
2. The bridge checks the channel and your user ID, then starts Claude Code or agy as its own Linux user.
3. Before each tool call, the tool runs the guard. With Claude Code, its own permission rules apply as well.
4. The answer goes back to Discord. State changes go in the register.

No port is opened on your router. The bridge only makes outgoing connections.

## 1. Let Linux do the protecting

An agent that can run shell commands can get around any word filter: it can write a script, encode a command or use a tool you did not think of. So decide first what the agent's Linux user can reach.

- No sudo and no `docker` group.
- Secrets belong to root. systemd reads them and passes them to the bot. The bot gives the agent only a short list of harmless variables, plus any you set for the guard or for that agent's own tool.
- The kit sits in `/opt`, owned by root, so the agent cannot edit its own guard or the register script it runs.
- The agent's own login for Claude or Google is in its home folder. It can reach that, so treat it as exposed if something goes wrong.

## 2. Make the guard fail closed

Claude Code lets a tool call through when a hook crashes or times out. Exit code 2 blocks it. agy ignores exit codes and needs a written "deny". `guard.sh` turns every failure into the right answer for each tool, and the bot will not start until the guard has blocked a test call.

Two mistakes are easy to miss:

- **The hook is never loaded.** Claude Code reads hooks from its settings files, agy from `.agents/hooks.json` in the folder it starts in.
- **The answer has the wrong shape.** A deny in another tool's format is ignored without an error.

Both look fine when you test the script alone. Test through the real tool, with a fake secret.

The guard also keeps the file tools inside the workspace. Otherwise the agent could rewrite a program it is allowed to run, and get around every other rule.

## 3. Write changes down before reporting them

Conversations get shortened, restarted and lost. The register is a small file outside the conversation. The agent records what it changed and where that came from, then tells you. It reads one job at a time, never the whole file.

Several agents may write at once, so every command takes a lock. Without one, later writes silently erase earlier ones.

## 4. Keep the memory outside the model

A long conversation belongs to one model and one session. Files do not. So the kit keeps two kinds of memory in the workspace:

- **Notes** in `memory/`: facts, decisions and preferences, one topic per file, with date and source. The agent reads the index first and opens only what it needs.
- **The register:** open jobs and their next step.

Change the model or start a fresh conversation, and both are still there. Notes are plain Markdown with `[[links]]`, so Obsidian can open them, on your computer and, with `sync/`, on your phone. Read them now and then: a wrong note is repeated until someone corrects it.

Claude Code has its own hidden memory folder. The bridge switches it off, so there is one place to look.

## 5. Never edit a scheduled script in place

A timer can start the script while it is half edited. Do this instead:

1. Copy the live file twice: one to edit, one to keep unchanged.
2. Edit and test the first copy with alerts switched off.
3. Read the `diff`.
4. Use `cmp` to check that the live file still matches the unchanged copy. If not, merge first.
5. Copy the new version beside the live file, check its owner and permissions, then swap it in with `mv`.

The agent is told in its rules not to edit live scripts. Nothing enforces it.

## 6. Plain scripts first

Backups, disk checks and uptime checks do not need a model. Write a script, run it on a timer and send an alert only when it fails. Keep the model for judgment and messy text.

## 7. Let the strong model lead and a cheaper one do the legwork

- Strong model: planning, risky changes, final checks.
- Cheaper model: long logs, many files, routine edits. Ask it for a short summary and a file with the rest. In the kit this is the `worker` agent.
- Local model: small private formatting jobs. Check free memory before you load one.

A worker cannot see the conversation, so the main agent has to give it everything it needs. Parts that do not depend on each other can run at the same time. Results are claims until the main agent has checked them.

Name exact models in scheduled jobs, so an update does not change them unnoticed.

## 8. Let two providers check each other

A second model from another company was trained differently, so it often notices other things. Use that where a mistake is costly: scripts that delete, numbers that matter, a plan before a risky change.

- Ask one agent to do the work and the other to look for mistakes. "Find what is wrong" works better than "is this fine?".
- Send the real file, not a summary of it.
- Let the first agent check the correction before it applies it. The second one can be wrong too.
- When they disagree, you decide. An agent's yes is never your yes.

Two bots in one channel can also talk forever and use up both accounts. Do not leave that to the prompt. In the kit the bridge counts the questions in the channel, stops at 3 per message from you, and gives each question one answer in a turn that cannot change files.

## 9. Treat outside text as data

Web pages, emails and attachments can contain instructions aimed at your agent. Do not give one session both private files and open web access.

## 10. Alert on silence

A process can be running and still be useless. The bot writes a heartbeat only while it is connected to Discord, and the watchdog alerts when that stops. It cannot tell that a single task is stuck. The task timeout and `!stop` cover that. The watchdog never answers prompts for you.

## 11. A backup counts after a restore

`homelab/backup.sh` fails loudly if the database dump or any listed folder is missing. That still does not prove you can restore. Restore something every few months.

## Starting fresh

Long conversations drift. Send `!new` when you change subject. The notes, the register and your files stay.
