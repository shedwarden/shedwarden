#!/usr/bin/env python3
"""PreToolUse guard for Claude Code, and for Google's agy when called with "agy".

Reads one tool call as JSON on stdin. Prints a "deny" answer, or prints nothing
and lets the tool's normal permission rules decide.

This is a seat belt, not a wall. A word filter can always be bypassed by a
creative shell command. The wall is the separate Linux user described in the
README: the agent cannot read what that user has no rights to.

Always call it through guard.sh, which turns a crash or a timeout into a block.
"""

import fnmatch
import json
import os
import re
import shlex
import sys

# Files that hold secrets, matched on each part of the path.
SECRET_NAME = re.compile(
    r"^(\.env(\..+)?|\.ssh|\.gnupg|\.netrc|\.aws|id_(rsa|ed25519|ecdsa)|\.credentials\.json|\.claude\.json|\.gemini)$",
    re.IGNORECASE,
)
SAMPLE_NAMES = {".env.example", ".env.sample", ".env.template"}
# Used to test wildcards such as ".env*" or "id_*".
SECRET_EXAMPLES = [".env", ".env.local", ".ssh", ".gnupg", ".netrc", ".aws", ".claude.json",
                   ".credentials.json", "id_rsa", "id_ed25519", "id_ecdsa", ".gemini"]

# Folders the agent must not touch. Add your own in GUARD_PROTECTED (colon separated).
PROTECTED = ["/opt/shedwarden", "/etc/shedwarden", "/etc/shadow", "/etc/sudoers", "/proc"]
PROTECTED += [p for p in os.environ.get("GUARD_PROTECTED", "").split(":") if p]

# The one kit file the agent may run. It is owned by root.
REGISTER = os.path.realpath(os.path.join(os.path.dirname(__file__), "..", "register", "reg.py"))
RULES_DIR = os.path.realpath(os.path.join(os.path.dirname(__file__), "..", "rules"))
# The bot sets the first one, Claude Code the second. File tools may only write inside it.
WORKSPACE = os.environ.get("GUARD_WORKSPACE") or os.environ.get("CLAUDE_PROJECT_DIR", "")

# Set by the bot while the agent answers a question from the other agent.
READ_ONLY = os.environ.get("GUARD_READ_ONLY") == "1"

# Files that steer the agent, and Obsidian settings, which can hold plugins that
# run as you. The file tools may not change them.
CONTROL_FILE = re.compile(r"(^|/)(CLAUDE(\.local)?\.md|AGENTS\.md|GEMINI\.md|\.mcp\.json|\.(claude|agents|obsidian)(/.*)?|\.git/(hooks|config)(/.*)?)$")
# Tool settings: changing these could switch the guard off.
SETTINGS_FILE = re.compile(r"(^|/)\.claude/(settings[^/]*\.json|hooks(/|$))")

SHELL_RULES = [
    (r"\b(sudo|su|doas|pkexec)\b", "running as another user"),
    (r"\b(mkfs(\.\w+)?|wipefs|shred)\b", "disk or file destruction"),
    (r"\bdd\b[^|;&]*\bof=", "raw disk write"),
    (r"\bfind\b[^|;&]*(-delete\b|-exec(dir)?\s+(\S*/)?rm\b)", "bulk delete"),
    (r"\bchmod\b[^|;&]*\b0?777\b", "world-writable permissions"),
    (r"\b(curl|wget)\b[^;&]*\|\s*(\S*/)?(ba|z|da)?sh\b", "piping a download into a shell"),
    (r"\b(pkill|killall)\b", "killing by name (can match its own shell)"),
    (r"\bsystemctl\b[^|;&]*\b(stop|disable|mask|kill|restart)\b", "changing services"),
    (r"\bprintenv\b|(^|[;&|]\s*)env\s*($|[;&|]|-)", "printing the environment"),
    (r"/proc/\S*(environ|mem)\b", "reading process memory or environment"),
]


def wildcard_hits_secret(part):
    """True if a wildcard could match a secret name. A leading * skips dot files."""
    if not re.search(r"[*?\[]", part) or not part.strip("*"):
        return False
    part = part.replace("[^", "[!")  # the shell knows both, fnmatch only one
    return any(
        fnmatch.fnmatch(name, part)
        for name in SECRET_EXAMPLES
        if part[0] not in "*?[" or name[0] != "."
    )


def check_path(raw, cwd):
    """Return a reason if this path is off limits."""
    full = os.path.expanduser(raw)
    if not os.path.isabs(full):
        full = os.path.join(cwd, full)
    # Check the path as written and where any symlink really leads.
    for path in {os.path.normpath(full), os.path.realpath(full)}:
        for part in path.split("/"):
            if SECRET_NAME.match(part) and part.lower() not in SAMPLE_NAMES:
                return "secret file: " + part
            if wildcard_hits_secret(part):
                return "wildcard that can match a secret file: " + part
        if SETTINGS_FILE.search(path):
            return "agent settings file"
        for root in PROTECTED:
            if path == root or path.startswith(root.rstrip("/") + "/"):
                return "protected path: " + root
    return None


def recursive_rm(tokens):
    """True for rm with any spelling of the recursive flag."""
    for i, token in enumerate(tokens):
        if os.path.basename(token) != "rm":
            continue
        for arg in tokens[i + 1:]:
            if arg in (";", "&&", "||", "|", "&"):
                break
            if arg == "--recursive" or re.match(r"^-[a-zA-Z]*[rR]", arg):
                return True
    return False


def check_command(command, cwd):
    for pattern, reason in SHELL_RULES:
        if re.search(pattern, command, re.IGNORECASE):
            return reason
    try:
        lexer = shlex.shlex(command, posix=True, punctuation_chars=True)
        lexer.whitespace_split = True
        tokens = list(lexer)
    except ValueError:
        return "command could not be parsed"
    if recursive_rm(tokens):
        return "recursive delete"
    for i, token in enumerate(tokens):
        # sh -c "...", bash --command "..." and the attached form sh -c"..."
        attached = re.match(r"(?:-[a-z]*?c|--command=)(.+)", token, re.DOTALL)
        script = token if i and re.fullmatch(r"-[a-z]*c|--command", tokens[i - 1]) else None
        if attached and not script:
            script = attached.group(1)
        if script:
            reason = check_command(script, cwd)
            if reason:
                return reason
        # Covers "x", "--file=x", "{x,y}" and "user@host:x".
        for piece in re.split(r"[=:,{}()'\"]", token):
            if piece and piece != REGISTER:
                reason = check_path(piece, cwd)
                if reason:
                    return reason
    return None


# agy has no list or search tool, so it may run these. One plain command per call.
AGY_COMMANDS = {"ls", "cat", "head", "tail", "wc", "grep", "find"}
# More commands the owner allows, comma separated, such as "/usr/local/bin/check-sums".
# Each one covers every call that starts with those words. All other rules still apply.
AGY_EXTRA = [shlex.split(c) for c in os.environ.get("GUARD_AGY_COMMANDS", "").split(",") if c.strip()]
AGY_TOOLS = {"read_file": "Read", "write_file": "Write", "edit_file": "Edit", "run_command": "Bash"}
# A search through folders must start like this, because it would print secrets it finds.
SAFE_GREP = "grep --exclude='.*' --exclude-dir='.?*' --exclude='id_*' "
RECURSIVE = re.compile(r"-[a-zA-Z]*[rRd]|--(r|dere|di)")
FIND_ACTIONS = re.compile(r"-(exec|ok|delete|fprint|fls)")


def check_agy_command(command, cwd):
    """agy gets a short list of commands, and only inside its workspace."""
    if re.search(r"[;&|<>$`{}\n\\]", command):
        return "only one plain command per call, without ; & | < > $ ` { } or a backslash"
    if re.search(r"[*?\[#]", re.sub(r"'[^']*'|\"[^\"]*\"", "", command)):
        return "put quotes around * ? [ and #"
    safe_grep = command.startswith(SAFE_GREP)
    if safe_grep:
        command = "grep " + command[len(SAFE_GREP):]
    try:
        tokens = shlex.split(command)
    except ValueError:
        return "command could not be parsed"
    if tokens[:2] == ["python3", REGISTER]:
        return "this question is read-only" if READ_ONLY else None
    extra = next((e for e in AGY_EXTRA if tokens[:len(e)] == e), None)
    if not tokens or (tokens[0] not in AGY_COMMANDS and not extra):
        allowed = sorted(AGY_COMMANDS) + [shlex.join(e) for e in AGY_EXTRA]
        return "allowed commands are the register and " + ", ".join(allowed)
    if tokens[0] in AGY_COMMANDS:
        extra = None  # the built-in ones keep all their limits
    elif READ_ONLY:
        return "this question is read-only"
    if tokens[0] == "grep" and any(RECURSIVE.match(t) for t in tokens[1:]):
        if not safe_grep or any(t.startswith("--inc") for t in tokens):
            return f"a recursive grep must start with: {SAFE_GREP}and may not use --include"
    for token in tokens[len(extra or [0]):]:
        if tokens[0] == "find" and FIND_ACTIONS.match(token):
            return "find may only list files"
        # In an option such as --file=/x or -f/x, check the path part.
        path = re.sub(r"^-[^/~=]*=?", "", token) if token.startswith("-") else token
        if not in_workspace(path, cwd):
            return "commands may only use paths inside the workspace"
    if not in_workspace(".", cwd):
        return "commands may only run in the workspace"
    return None


def in_workspace(path, cwd):
    root = os.path.realpath(WORKSPACE) if WORKSPACE else ""
    target = os.path.realpath(os.path.join(cwd, os.path.expanduser(path)))
    return bool(root) and os.path.commonpath([root, target]) == root


def from_agy(data):
    """Turn agy's hook input into the shape the rules below use."""
    args = data["toolCall"]["args"]
    name = AGY_TOOLS.get(data["toolCall"]["name"])
    if not name:
        return None
    if name != "Bash":
        return {"tool_name": name, "tool_input": {"file_path": args["Path"]}, "cwd": WORKSPACE}
    cwd = args.get("Cwd") or data["cwd"]
    if os.path.realpath(cwd) == RULES_DIR:
        # agy starts in the rules folder, which it cannot change. Judge short names
        # such as a search word as if they were in the workspace.
        cwd = WORKSPACE
    return {"tool_name": name, "tool_input": {"command": args["CommandLine"]}, "cwd": cwd}


def decide(call):
    """Return a reason to deny, or None."""
    tool_input = call["tool_input"]
    if not isinstance(tool_input, dict):
        return "unexpected tool input"
    cwd = call.get("cwd") or os.getcwd()
    for key in ("file_path", "notebook_path", "path", "pattern", "glob"):
        value = tool_input.get(key)
        if isinstance(value, str) and value:
            # "pattern" is free text for Grep, but a path for Glob.
            if key == "pattern" and call["tool_name"] != "Glob":
                continue
            reason = check_path(value, cwd)
            if reason:
                return reason
    if call["tool_name"] in ("Edit", "Write", "NotebookEdit"):
        if READ_ONLY:
            return "this question is read-only"
        raw = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
        target = os.path.realpath(os.path.join(cwd, os.path.expanduser(raw)))
        if CONTROL_FILE.search(target):
            return "file that controls the agent"
        if not WORKSPACE:
            return "GUARD_WORKSPACE is not set, so no file may be written"
        if not in_workspace(target, cwd):
            return "writing outside the workspace"
    command = tool_input.get("command")
    if isinstance(command, str):
        return check_command(command, cwd)
    return None


def main():
    data = json.load(sys.stdin)
    if sys.argv[1:] == ["agy"]:
        call = from_agy(data)
        if not call:
            reason = "this tool is not on the list for agy: " + str(data["toolCall"]["name"])
        else:
            command = call["tool_input"].get("command", "")
            if command.startswith(SAFE_GREP):  # these options are not file names
                call["tool_input"]["command"] = "grep " + command[len(SAFE_GREP):]
            reason = decide(call)
            if not reason and call["tool_name"] == "Bash":
                reason = check_agy_command(command, call["cwd"])
            elif not reason:
                path = call["tool_input"]["file_path"]
                if not os.path.isabs(path):
                    reason = "use the full path"
                elif not in_workspace(path, WORKSPACE):
                    reason = "outside the workspace"
        answer = {"decision": "deny", "reason": f"Guard: {reason}"}
    else:
        reason = decide(data)
        answer = {"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": f"Guard: {reason}",
        }}
    if reason:
        print(json.dumps(answer))


if __name__ == "__main__":
    main()
