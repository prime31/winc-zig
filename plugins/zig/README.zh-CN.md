# Zig

[English](README.md) · 简体中文

使用 `zig` 命令运行 Zig 文件，构建、运行、测试和格式化 Zig 项目，运行 `.vscode/tasks.json` 中的任务，保存时
使用 `zig fmt` 格式化，并使用 `zls` 语言服务器。

本插件是 DEEIX-AI/winc-plugins 中官方 `winc.zig` 插件的分支。启用本插件时请停用或移除 `winc.zig`，否则每个
命令会出现两次。

## 所需程序

本插件启动 `zig`、`zls` 与 `python3`，并通过 `sh` 运行两个构建步骤命令所用的脚本。

- **Zig。** macOS 上执行 `brew install zig`，Windows 上执行 `winget install zig.zig`，或使用
  ziglang.org/download 提供的压缩包并将其目录加入 `PATH`。Linux 发行版的软件包往往低于当前版本。
- **zls。** 语言服务器，从 zigtools.org/zls/install 获取并放入 `PATH`。其版本须与 Zig 的版本一致。
- **Python 3。** 仅 `.vscode/tasks.json` 的任务需要。macOS 随 Xcode 命令行工具提供，多数 Linux 发行版自带。

Zig 在各版本之间变化较大，项目可能需要编写时所用的特定 Zig 版本。

## 语言服务器

本插件为 Zig 文件启动 `zls`，提供补全、错误与警告、跳转到定义、查找引用和重命名。请在「设置 → 模块」中开启
语言服务器，并在 Winc 询问时为项目启用。

## 格式化

本插件在保存时以及手动格式化文档时，使用 `zig fmt --stdin` 格式化 Zig 与 ZON 文件。存在语法错误的
文件保持原样。在 Winc 设置中为 Zig 指定的格式化命令（`format.commands`）优先于本插件提供的命令。

## 命令

| 命令 | 作用 |
| ---- | ---- |
| Zig：运行文件 | 保存当前文件，在终端中从文件所在目录执行 `zig run <文件>`。 |
| Zig：构建 | 保存全部文件，在终端中于项目目录执行 `zig build`。 |
| Zig：构建并显示摘要 | 保存全部文件，在终端中执行 `zig build --summary all`，构建结束后输出每个步骤及其结果。 |
| Zig：构建步骤… | 列出 `zig build -l` 报告的 `build.zig` 步骤，保存全部文件后在终端中执行 `zig build <步骤>`。 |
| Zig：带参数构建步骤… | 询问步骤与参数，保存全部文件后在终端中执行 `zig build <步骤> -- <参数>`。 |
| Zig：构建并运行 | 保存全部文件，在终端中于项目目录执行 `zig build run`。 |
| Zig：运行测试 | 保存全部文件，在终端中于项目目录执行 `zig build test`。 |
| Zig：格式化项目 | 保存全部文件，在终端中于项目目录执行 `zig fmt .`。该命令直接改写 Zig 文件，并列出被修改的文件。 |
| Zig：运行任务… | 列出 `.vscode/tasks.json` 中的任务，保存全部文件后在终端中运行所选任务。 |
| Zig：运行默认构建任务 | 保存全部文件，在终端中运行 `.vscode/tasks.json` 的默认构建任务。 |

所有命令都在终端中运行，因此构建开始时终端会打开。

**可用范围。** 「运行文件」适用于 `.zig` 文件，提供插件栏按钮、Zig 文档中的快捷键 `ctrl+alt+n`，以及文件、
标签与编辑区右键菜单中的菜单项。「构建」「构建并显示摘要」「构建步骤…」「带参数构建步骤…」「构建并运行」
「运行测试」与「格式化项目」要求项目目录或其下最多两层目录中存在 `build.zig`，位于文件树的目录右键菜单中。「构建」与
「运行测试」在 Zig 文档中还提供插件栏按钮。两个任务命令要求项目目录中存在 `.vscode/tasks.json`。
「运行任务…」在 Zig 文档中还提供插件栏按钮，并位于项目菜单中。

**问题。** 在终端输出中，形如 `src/main.zig:3:5: error: use of undeclared identifier 'foo'` 的编译器信息
以及调用栈中的文件行会成为链接。按住 ⌘（Windows 与 Linux 上为 Ctrl）点击即可打开文件并跳转到该行。

## 构建步骤

`zig build` 成功时不输出任何内容。「构建并显示摘要」会输出步骤树，包括每个步骤的耗时与内存占用，以及是否
来自缓存。

「构建步骤…」每次打开时都会执行 `zig build -l`，列出每个步骤及其说明，并标出默认步骤。项目中上次运行的
步骤会被预先选中。列出步骤需要编译 `build.zig`，因此文件变化后列表可能稍有延迟；`build.zig` 无法编译时
列表为空。

「带参数构建步骤…」用于其程序需要读取参数的步骤，例如 `zig build bake -- --world levels/one.world`。它显示
同样的步骤列表和一个参数输入框。Zig 不会报告哪些步骤接受参数，因此插件无法标出它们。步骤说明中若写明
参数（例如 `b.step("bake", "Bake a world: --world <file>")`），会显示在列表中。参数按终端中的规则
拆分为词，因此引号、`~`、`$VAR` 与 `*` 均可使用，路径相对于 `build.zig` 所在的目录。该命令为每个项目
记住上次的步骤与参数，与「构建步骤…」记住的步骤互不影响。

## 任务

「运行任务…」每次打开时都会读取 `.vscode/tasks.json`，因此列表随文件变化，无需重新加载。每一项显示任务的
标签，以及任务的 `detail` 或命令行。项目中上次运行的任务会被预先选中。

- **任务类型。** `shell` 与 `process` 任务，以及只有 `dependsOn` 的任务。其他类型的任务（如 `npm`）不会
  列出。带有 `"hide": true` 的任务不会列出，但仍会作为依赖运行。
- **依赖。** `dependsOn` 中的任务先依次运行，每个任务只运行一次。任务失败时停止运行。
- **选项。** `options.cwd`、`options.env` 与 `options.shell`，文件顶层的同名键，以及 `osx` 与 `linux`
  覆盖项。shell 任务在 `$SHELL` 中运行。
- **变量。** `${workspaceFolder}`、`${workspaceFolderBasename}`、`${cwd}`、`${userHome}`、
  `${pathSeparator}`、`${env:NAME}`、`${defaultBuildTask}`，以及针对当前文件的 `${file}`、
  `${relativeFile}`、`${relativeFileDirname}`、`${fileBasename}`、`${fileBasenameNoExtension}`、
  `${fileExtname}`、`${fileDirname}` 与 `${fileDirnameBasename}`。任务使用其他变量（如
  `${input:name}`）时，在运行任何命令之前停止并显示提示。
- **默认构建任务。** 带有 `"isDefault": true` 的构建任务，或 `build` 组中唯一的任务。

任务会运行项目的 `tasks.json` 中的命令。请只在信任的项目中运行任务。任务列表会在选择之前显示每条命令行。

## 设置

| 设置 | 作用 |
| ---- | ---- |
| Zig 项目目录 | 默认为空。`build.zig` 所在的目录，相对于项目目录，例如 `engine` 或 `packages/engine`。「构建」「构建并显示摘要」「构建步骤…」「构建并运行」「运行测试」与「格式化项目」在该目录中运行。 |
| 优化模式 | 初始为「项目默认」，不传递任何参数，在多数项目中即 Debug。ReleaseSafe、ReleaseFast 与 ReleaseSmall 会为「构建」「构建并显示摘要」「构建步骤…」「构建并运行」与「运行测试」添加 `-Doptimize=<模式>`。 |
| 在终端中显示构建 | 默认开启。关闭后，「Zig：构建」在后台运行，并将编译器的错误、警告与注释作为诊断显示在相应文件中，再次运行时替换上一次的结果。 |

## 已知限制

- 「构建并运行」与「运行测试」使用 `zig init` 生成的 `run` 与 `test` 步骤。`build.zig` 中没有这些步骤时，
  命令失败并显示 `zig build` 的提示。
- 「构建」「构建并运行」与「运行测试」可能会下载 `build.zig.zon` 中列出的依赖。
- 未设置「Zig 项目目录」时，命令在项目目录中运行，项目目录中须含有 `build.zig`。该设置对所有项目生效，
  打开布局不同的项目时请清空或修改。目录不存在时，命令无法启动。
- 「项目默认」以外的优化模式要求 `build.zig` 调用 `b.standardOptimizeOption`，否则 `zig build` 会因该选项
  报错并停止。与「Zig 项目目录」一样，该设置对所有项目生效。
- 「运行文件」与任务命令不使用「Zig 项目目录」与「优化模式」。任务在 `.vscode/tasks.json` 所在的项目目录中运行。
- 在远程项目中，`zig` 命令在远程主机上运行，远程主机须安装 Zig。任务命令使用插件目录中的脚本，因此仅在本地
  项目中可用。
- 「构建步骤…」「带参数构建步骤…」与任务命令仅在 macOS 与 Linux 的本地项目中可用。
- 「运行任务…」需要打开一个文件，因为任务可能使用 `${file}`。「运行默认构建任务」不需要。
- `dependsOn` 中的任务依次运行，设置 `"dependsOrder": "parallel"` 时也是如此。`problemMatcher`、
  `presentation`、`isBackground` 与 `inputs` 会被忽略。
