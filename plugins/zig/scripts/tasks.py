#!/usr/bin/env python3
"""List and run the tasks of a project's .vscode/tasks.json.

    tasks.py list <project-root>
    tasks.py run <project-root> <label> [<current-file>]
    tasks.py default <project-root>

"list" prints one task per line as "label<TAB>text", the form Winc reads for a
choice input. "run" runs a task and the tasks it depends on. "default" runs the
default build task. Only the Python standard library is used, and the syntax
stays compatible with Python 3.8.
"""

import json
import os
import re
import subprocess
import sys

TASKS_FILE = os.path.join(".vscode", "tasks.json")
RUNNABLE_TYPES = ("shell", "process")
OS_KEY = {"darwin": "osx", "win32": "windows"}.get(sys.platform, "linux")
FILE_VARIABLES = (
    "file",
    "fileWorkspaceFolder",
    "relativeFile",
    "relativeFileDirname",
    "fileBasename",
    "fileBasenameNoExtension",
    "fileExtname",
    "fileDirname",
    "fileDirnameBasename",
)
VARIABLE = re.compile(r"\$\{([^}]+)\}")


class TaskError(Exception):
    pass


def strip_jsonc(text):
    """Remove // and /* */ comments and trailing commas, leaving strings alone."""
    out = []
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c == '"':
            j = i + 1
            while j < n and text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            out.append(text[i : j + 1])
            i = j + 1
        elif text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j < 0 else j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            i = n if j < 0 else j + 2
            out.append(" ")
        else:
            out.append(c)
            i += 1
    # Strings are single list items here, so a "," item is always structural.
    kept = []
    for index, part in enumerate(out):
        if part == ",":
            rest = index + 1
            while rest < len(out) and out[rest].isspace():
                rest += 1
            if rest < len(out) and out[rest] in ("}", "]"):
                continue
        kept.append(part)
    return "".join(kept)


def load(root):
    path = os.path.join(root, TASKS_FILE)
    try:
        with open(path, encoding="utf-8-sig") as handle:
            text = handle.read()
    except OSError as error:
        raise TaskError("Cannot read %s: %s" % (path, error.strerror))
    try:
        config = json.loads(strip_jsonc(text))
    except ValueError as error:
        raise TaskError("%s is not valid JSON: %s" % (path, error))
    if not isinstance(config, dict):
        raise TaskError("%s must hold an object" % path)
    tasks = config.get("tasks")
    if not isinstance(tasks, list):
        raise TaskError('%s has no "tasks" list' % path)
    return config


def text_of(value):
    """A command or argument is a string or {"value": ..., "quoting": ...}."""
    if isinstance(value, dict):
        value = value.get("value", "")
    if isinstance(value, list):
        return " ".join(str(item) for item in value)
    return value if isinstance(value, str) else ""


def platform_layer(source):
    layer = source.get(OS_KEY)
    return layer if isinstance(layer, dict) else {}


def merged_options(*sources):
    options = {}
    env = {}
    for source in sources:
        current = source.get("options")
        if not isinstance(current, dict):
            continue
        for key in ("cwd", "shell"):
            if key in current:
                options[key] = current[key]
        if isinstance(current.get("env"), dict):
            env.update(current["env"])
    options["env"] = env
    return options


def resolve(config, task):
    """Apply the file-level defaults and the per-system overrides of a task."""
    layers = (config, platform_layer(config), task, platform_layer(task))
    resolved = dict(task)
    for key in ("type", "command", "args"):
        for layer in layers:
            if key in layer:
                resolved[key] = layer[key]
    resolved["options"] = merged_options(*layers)
    return resolved


def label_of(task):
    for key in ("label", "taskName"):
        if isinstance(task.get(key), str) and task[key].strip():
            return task[key]
    return text_of(task.get("command"))


def dependencies(task):
    depends = task.get("dependsOn")
    if depends is None:
        return []
    return depends if isinstance(depends, list) else [depends]


def is_runnable(task):
    if text_of(task.get("command")):
        return task.get("type", "process") in RUNNABLE_TYPES
    return bool(dependencies(task))


def collect(config):
    """Runnable tasks by label, in file order. An earlier duplicate wins."""
    tasks = {}
    for raw in config["tasks"]:
        if not isinstance(raw, dict):
            continue
        task = resolve(config, raw)
        label = label_of(task)
        if label and label not in tasks and is_runnable(task):
            tasks[label] = task
    return tasks


def group_of(task):
    """Return (kind, is_default) of the task's group."""
    group = task.get("group")
    if isinstance(group, dict):
        return group.get("kind"), group.get("isDefault") is True
    return group, False


def default_build_label(tasks):
    build = [label for label, task in tasks.items() if group_of(task)[0] == "build"]
    marked = [label for label in build if group_of(tasks[label])[1]]
    if len(marked) == 1:
        return marked[0]
    if not marked and len(build) == 1:
        return build[0]
    return None


def preview(task):
    """Unexpanded command line shown next to the label in the task list."""
    if isinstance(task.get("detail"), str) and task["detail"].strip():
        return task["detail"]
    command = text_of(task.get("command"))
    if not command:
        return "-> " + ", ".join(str(item) for item in dependencies(task))
    args = task.get("args") if isinstance(task.get("args"), list) else []
    return " ".join([command] + [text_of(arg) for arg in args])


def one_line(text, limit):
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def list_tasks(root):
    tasks = collect(load(root))
    for label, task in tasks.items():
        # A label with a tab or line break cannot be a line of the list.
        if task.get("hide") is True or any(ord(char) < 32 for char in label):
            continue
        print("%s\t%s · %s" % (label, label, one_line(preview(task), 80)))
    return 0


class Variables:
    def __init__(self, root, current_file, tasks):
        self.root = root
        self.file = current_file
        self.tasks = tasks

    def value(self, name):
        if name in ("workspaceFolder", "workspaceRoot", "cwd", "fileWorkspaceFolder"):
            return self.root
        if name == "workspaceFolderBasename":
            return os.path.basename(self.root)
        if name == "userHome":
            return os.path.expanduser("~")
        if name in ("pathSeparator", "/"):
            return os.sep
        if name == "defaultBuildTask":
            return default_build_label(self.tasks) or ""
        if name.startswith("env:"):
            return os.environ.get(name[4:], "")
        if name in FILE_VARIABLES:
            return self.file_value(name)
        raise TaskError("${%s} is not supported" % name)

    def file_value(self, name):
        if not self.file:
            raise TaskError(
                "${%s} needs the current file. Open a file and use Zig: Run Task…" % name
            )
        path = self.file
        folder = os.path.dirname(path)
        base = os.path.basename(path)
        if name == "file":
            return path
        if name == "relativeFile":
            return os.path.relpath(path, self.root)
        if name == "relativeFileDirname":
            return os.path.relpath(folder, self.root)
        if name == "fileBasename":
            return base
        if name == "fileBasenameNoExtension":
            return os.path.splitext(base)[0]
        if name == "fileExtname":
            return os.path.splitext(base)[1]
        if name == "fileDirname":
            return folder
        return os.path.basename(folder)

    def expand(self, text):
        return VARIABLE.sub(lambda match: self.value(match.group(1)), text)


def has_bare_space(text):
    """Whether text has a space outside quotes, so the shell would split it."""
    if len(text) >= 2 and text[0] in "\"'" and text[-1] == text[0]:
        return False
    open_quote = None
    for char in text:
        if char == open_quote:
            open_quote = None
        elif open_quote is None and char in "\"'":
            open_quote = char
        elif open_quote is None and char.isspace():
            return True
    # A quote that never closes, as in "it's here", is text and not quoting.
    return open_quote is not None and any(char.isspace() for char in text)


def quote(value, variables, plain_may_quote):
    """Quote one word of a shell command line the way VS Code does.

    A plain string is single-quoted only when it has a space outside quotes.
    An object chooses its quoting: escape, strong (single) or weak (double).
    """
    text = variables.expand(text_of(value))
    quoting = value.get("quoting") if isinstance(value, dict) else None
    if quoting == "escape":
        return re.sub(r"([\s\"'\\$`&|;<>()*?#~!{}\[\]])", r"\\\1", text)
    if quoting == "weak":
        return '"%s"' % re.sub(r'(["\\])', r"\\\1", text)
    if quoting == "strong" or (quoting is None and plain_may_quote and has_bare_space(text)):
        return "'%s'" % text.replace("'", "'\\''")
    return text


def build_argv(task, variables):
    """Return (argv, command line to show) of a task that has a command."""
    command = task.get("command")
    args = task.get("args") if isinstance(task.get("args"), list) else []
    if task.get("type", "process") == "process":
        argv = [variables.expand(text_of(part)) for part in [command] + args]
        return argv, " ".join(argv)
    # VS Code passes a command without args to the shell as written.
    words = [quote(command, variables, bool(args))]
    words += [quote(arg, variables, True) for arg in args]
    line = " ".join(words)
    shell = task["options"].get("shell")
    shell = shell if isinstance(shell, dict) else {}
    executable = shell.get("executable") or os.environ.get("SHELL") or "/bin/sh"
    shell_args = [variables.expand(str(arg)) for arg in shell.get("args") or []]
    if "-c" not in shell_args:
        shell_args.append("-c")
    return [variables.expand(executable)] + shell_args + [line], line


def run_order(tasks, label):
    """Tasks to run for a label: its dependencies first, each task once."""
    order = []
    state = {}

    def visit(name, parent):
        if not isinstance(name, str):
            raise TaskError('"dependsOn" of "%s" must name tasks by label' % parent)
        if name not in tasks:
            if parent:
                raise TaskError('Task "%s" depends on "%s", which is not a task '
                                "this plugin can run" % (parent, name))
            raise TaskError('No task "%s" that this plugin can run in %s'
                            % (name, TASKS_FILE))
        if state.get(name) == "done":
            return
        if state.get(name) == "open":
            raise TaskError('Task "%s" depends on itself' % name)
        state[name] = "open"
        for dependency in dependencies(tasks[name]):
            visit(dependency, name)
        state[name] = "done"
        order.append(name)

    visit(label, None)
    return order


def run_one(label, task, variables):
    if not text_of(task.get("command")):
        return 0
    argv, line = build_argv(task, variables)
    cwd = variables.expand(str(task["options"].get("cwd") or variables.root))
    cwd = os.path.normpath(os.path.join(variables.root, cwd))
    if not os.path.isdir(cwd):
        raise TaskError('Task "%s" has no working folder %s' % (label, cwd))
    env = dict(os.environ)
    for key, value in task["options"]["env"].items():
        env[str(key)] = variables.expand(str(value))
    print("==> %s: %s" % (label, line), flush=True)
    try:
        code = subprocess.call(argv, cwd=cwd, env=env)
    except OSError as error:
        raise TaskError('Task "%s" could not start %s: %s'
                        % (label, argv[0], error.strerror))
    return 128 - code if code < 0 else code


def run(root, label, current_file):
    tasks = collect(load(root))
    variables = Variables(root, current_file, tasks)
    for name in run_order(tasks, label):
        code = run_one(name, tasks[name], variables)
        if code:
            print('==> Task "%s" failed with exit code %d' % (name, code), flush=True)
            return code
    return 0


def run_default(root):
    tasks = collect(load(root))
    label = default_build_label(tasks)
    if label is None:
        raise TaskError(
            "No default build task in %s. Mark one task with "
            '"group": { "kind": "build", "isDefault": true }' % TASKS_FILE
        )
    return run(root, label, None)


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        if len(argv) == 3 and argv[1] == "list":
            return list_tasks(os.path.abspath(argv[2]))
        if len(argv) in (4, 5) and argv[1] == "run":
            current_file = os.path.abspath(argv[4]) if argv[4:] and argv[4] else None
            return run(os.path.abspath(argv[2]), argv[3], current_file)
        if len(argv) == 3 and argv[1] == "default":
            return run_default(os.path.abspath(argv[2]))
    except TaskError as error:
        print("tasks.json: %s" % error, file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
