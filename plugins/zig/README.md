# Zig

English · [简体中文](README.zh-CN.md)

Run Zig files, build, run, test and format Zig projects with the `zig` command, run the tasks of
`.vscode/tasks.json`, format on save with `zig fmt`, and use the `zls` language server.

This plugin is a fork of the official `winc.zig` plugin from DEEIX-AI/winc-plugins. Disable or
remove `winc.zig` while this one is on, or every command appears twice.

## Requirements

The plugin starts `zig`, `zls` and `python3`, and `sh` for the scripts behind the two Build Step
commands.

- **Zig.** `brew install zig` on macOS, `winget install zig.zig` on Windows, or the archive from
  ziglang.org/download with its folder on `PATH`. Distribution packages on Linux are often older
  than the current release.
- **zls.** The language server, from zigtools.org/zls/install, on `PATH`. Its version must match
  the version of Zig.
- **Python 3.** Needed only for the tasks of `.vscode/tasks.json`. macOS has it with the Xcode
  command line tools, and most Linux distributions include it.

Zig changes between releases, so a project may need the exact Zig version it was written for.

## Language server

The plugin starts `zls` for Zig files, which gives completion, errors and warnings, Go to
Definition, Find References and rename. Turn on Language Servers under Settings → Modules, and
enable them for the project when Winc asks.

## Formatting

The plugin formats Zig and ZON files with `zig fmt --stdin` when they are saved, and when you
format a document yourself. A file with a syntax error is left as it is. A format command set for
Zig in the Winc settings (`format.commands`) is used instead of the one from the plugin.

## Commands

| Command | What it does |
| ------- | ------------ |
| Zig: Run File | Saves the current file and runs `zig run <file>` in the terminal, from the file's folder. |
| Zig: Build | Saves all files and runs `zig build` in the terminal, in the project folder. |
| Zig: Build with Summary | Saves all files and runs `zig build --summary all` in the terminal, which prints every step and its result after the build. |
| Zig: Build Step… | Lists the steps of `build.zig` that `zig build -l` reports, then saves all files and runs `zig build <step>` in the terminal. |
| Zig: Build Step with Arguments… | Asks for a step and for arguments, then saves all files and runs `zig build <step> -- <arguments>` in the terminal. |
| Zig: Build and Run | Saves all files and runs `zig build run` in the terminal, in the project folder. |
| Zig: Run Tests | Saves all files and runs `zig build test` in the terminal, in the project folder. |
| Zig: Format Project | Saves all files and runs `zig fmt .` in the terminal, in the project folder. It rewrites the Zig files in place and lists the files it changed. |
| Zig: Run Task… | Lists the tasks of `.vscode/tasks.json`, then saves all files and runs the chosen task in the terminal. |
| Zig: Run Default Build Task | Saves all files and runs the default build task of `.vscode/tasks.json` in the terminal. |

Every command runs in the terminal, so the terminal opens when a build starts.

**Where they appear.** Run File is available for `.zig` files. It has a plugin toolbar button, the
key binding `ctrl+alt+n` in Zig documents, and an entry in the file, tab and editor menus. Build,
Build with Summary, Build Step…, Build Step with Arguments…, Build and Run, Run Tests and Format
Project need `build.zig` in the project folder, or up to two folders below it, and are in the
folder menu of the file tree.
Build and Run Tests also have plugin toolbar buttons in Zig documents. The two task commands need
`.vscode/tasks.json` in the project folder. Run Task… also has a plugin toolbar button in Zig
documents and an entry in the project menu.

**Problems.** In the terminal output, compiler messages such as
`src/main.zig:3:5: error: use of undeclared identifier 'foo'` and the file lines of stack traces
become links. Hold ⌘ (Ctrl on Windows and Linux) and click to open the file at that line.

## Build steps

A successful `zig build` prints nothing. Build with Summary prints the tree of steps, with the time
and memory each one took and whether it came from the cache.

Build Step… runs `zig build -l` each time it opens and lists every step with its description. The
default step is marked. The last step you ran in the project is selected first. Listing the steps
compiles `build.zig`, so the list can take a moment after the file changes, and a `build.zig` that
does not compile gives an empty list.

Build Step with Arguments… is for a step whose program reads arguments, such as
`zig build bake -- --world levels/one.world`. It shows the same list of steps and a field for the
arguments. Zig does not report which steps take arguments, so the plugin cannot mark them. A step
description that names its arguments, such as `b.step("bake", "Bake a world: --world <file>")`,
shows up in the list. The arguments are split into words as in a terminal, so quotes, `~`, `$VAR`
and `*` work, and paths are relative to the folder that holds `build.zig`. The command remembers
its last step and arguments for each project, apart from the step of Build Step….

## Tasks

Run Task… reads `.vscode/tasks.json` each time it opens, so the list follows the file without a
reload. Each entry shows the label and the `detail` of the task, or its command line. The last task
you ran in the project is selected first.

- **Task types.** `shell` and `process` tasks, and tasks that only have `dependsOn`. Tasks of other
  types, such as `npm`, are not listed. Tasks with `"hide": true` are not listed and still run as
  dependencies.
- **Dependencies.** The tasks in `dependsOn` run first, one after another, each once. A task that
  fails stops the run.
- **Options.** `options.cwd`, `options.env` and `options.shell`, the same keys at the top of the
  file, and the `osx` and `linux` overrides. A shell task runs in `$SHELL`.
- **Variables.** `${workspaceFolder}`, `${workspaceFolderBasename}`, `${cwd}`, `${userHome}`,
  `${pathSeparator}`, `${env:NAME}`, `${defaultBuildTask}`, and for the current file `${file}`,
  `${relativeFile}`, `${relativeFileDirname}`, `${fileBasename}`, `${fileBasenameNoExtension}`,
  `${fileExtname}`, `${fileDirname}` and `${fileDirnameBasename}`. A task with another variable,
  such as `${input:name}`, stops with a message before anything runs.
- **Default build task.** The build task with `"isDefault": true`, or the only task in the `build`
  group.

A task runs the commands that the project's `tasks.json` holds. Run tasks only in projects you
trust. The task list shows each command line before you choose.

## Settings

| Setting | What it does |
| ------- | ------------ |
| Zig Project Folder | Empty by default. The folder that holds `build.zig`, relative to the project folder, such as `engine` or `packages/engine`. Build, Build with Summary, Build Step…, Build and Run, Run Tests and Format Project run there. |
| Optimize Mode | Project Default at first, which passes nothing and is Debug in most projects. ReleaseSafe, ReleaseFast and ReleaseSmall add `-Doptimize=<mode>` to Build, Build with Summary, Build Step…, Build and Run and Run Tests. |
| Show Build in Terminal | On by default. When off, Zig: Build runs in the background and shows compiler errors, warnings and notes as diagnostics in the files. A new run replaces the previous results. |

## Known limits

- Build and Run and Run Tests use the `run` and `test` steps that `zig init` creates. A `build.zig`
  without these steps makes the commands fail with a message from `zig build`.
- Build, Build and Run and Run Tests may download the dependencies listed in `build.zig.zon`.
- Without Zig Project Folder, the commands run in the project folder, which must contain
  `build.zig`. The setting applies to every project, so clear it or change it when you open a
  project with another layout. A folder that does not exist makes the commands fail to start.
- Optimize Mode other than Project Default needs a `build.zig` that calls
  `b.standardOptimizeOption`. Without it `zig build` stops with an error about the option. Like
  Zig Project Folder, the setting applies to every project.
- Run File and the task commands do not use Zig Project Folder or Optimize Mode. Tasks run from the project folder,
  where `.vscode/tasks.json` is.
- In a remote project the `zig` commands run on the remote host, which needs Zig installed. The
  task commands use a script in the plugin folder, so they are available in local projects only.
- Build Step…, Build Step with Arguments… and the task commands are available on macOS and Linux,
  in local projects.
- Run Task… needs an open file, because a task may use `${file}`. Run Default Build Task does not.
- Tasks in `dependsOn` run in sequence, also with `"dependsOrder": "parallel"`. `problemMatcher`,
  `presentation`, `isBackground` and `inputs` are ignored.
