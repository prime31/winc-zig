# Changelog

## 1.6.0

- Build Step with Arguments… asks for a step and for arguments and runs
  `zig build <step> -- <arguments>`, on macOS and Linux.

## 1.5.0

- The plugin id is `prime31.zig`. It is a fork of the official `winc.zig` plugin.
- Format Zig and ZON files with `zig fmt --stdin` on save.
- The new setting Optimize Mode adds `-Doptimize=<mode>` to the build, run and test commands.

## 1.4.0

- The new setting Zig Project Folder names the folder that holds `build.zig` when it is not the
  project folder. The build, test and format commands run there.
- The build commands are available when `build.zig` is up to two folders below the project folder.

## 1.3.0

- Build with Summary runs `zig build --summary all`, which prints every step and its result.
- Build Step… lists the steps that `zig build -l` reports for `build.zig` and runs the chosen one,
  on macOS and Linux.

## 1.2.0

- Start the `zls` language server for Zig files.
- Run Task… lists the tasks of `.vscode/tasks.json` and runs the chosen one in the terminal. Run
  Default Build Task runs the default build task. Both need Python 3, on macOS and Linux.
- Build runs in the terminal, so the terminal opens when a build starts. The new setting Show Build
  in Terminal turns this off and brings back the background build with diagnostics in the files.
- Requires Winc 0.3.798 or later.

## 1.1.1

- Adopt the versioned plugin manifest and repository layout.

## 1.1.0

- Plugin toolbar buttons for Build and Run Tests in Zig files of projects with `build.zig`, next to
  Run File.

## 1.0.0

- First release.
- Run File runs the current `.zig` file with `zig run`.
- Build, Build and Run, Run Tests and Format Project for projects with `build.zig`.
- Build shows compiler errors, warnings and notes in the editor.
- Tab bar button and `ctrl+alt+n` for Run File in Zig files.
- English and Simplified Chinese interface text.
