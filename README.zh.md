# tiny-trellis (tt)

[English](README.md) | 中文

面向编程代理的轻量级项目工作流工具——为 **Claude Code**、**Codex**、**Antigravity** 和 **DeepSeek Harness** 提供原生集成，同时提供通用的 `AGENTS.md` + `.agents/skills/` 底座，适用于其他工具（Cursor、Windsurf、OpenCode 等）。设计说明见 [`docs/design.md`](docs/design.md)；受管块、技能与审查子代理的中文对照阅读版见 [`docs/zh/`](docs/zh/)。

面向用户的 CLI 提示、状态看板和状态栏支持英文（`en`）和中文（`zh`），默认按系统语言自动识别，也可通过 `--lang en|zh` 或环境变量 `TT_LANG` 覆盖。

## 环境要求

- **Python 3.9 或更高版本**（仅使用标准库；克隆仓库后无需 `pip`，也不需要联网下载依赖）
- **Git**
- **Windows Shell**：验证命令默认在 Git Bash 中执行；未安装 Git Bash 时自动回退到 PowerShell 7
- **至少一个受支持的编程代理**：Claude Code、Codex、Antigravity、DeepSeek Harness（`>=0.2.2-rc.5`），或任何支持读取 `AGENTS.md` 和 `.agents/skills/` 的工具（如 Cursor、Windsurf、OpenCode）

## 快速开始

### 1. 在新机器上部署 `tt`（每台机器一次）

1. 克隆本仓库，并在仓库目录中运行启动脚本安装 `tt` 命令：
   - **macOS / Linux / Git Bash**：
     ```bash
     git clone <repository url> tiny-trellis
     cd tiny-trellis
     ./bin/tt install
     ```
   - **Windows（cmd / PowerShell）**：
     ```powershell
     git clone <repository url> tiny-trellis
     cd tiny-trellis
     .\bin\tt install
     ```
   如果启动脚本所在目录尚不在 `PATH` 中，按提示确认将其写入用户级 `PATH`（或直接加上 `--add-path`）。
2. 打开一个**新的终端窗口**，验证安装结果：
   ```bash
   tt --version
   ```
   `tt install` 默认会把运行时文件拷贝到 `~/.tiny-trellis/`，安装完成后移动或删除刚才克隆的 `tiny-trellis` 目录不会影响 `tt` 正常使用。

### 2. 在新项目中初始化 `tt`

1. 进入目标项目根目录并运行 `tt init`：
   ```bash
   cd /path/to/your-project
   tt init
   ```
   在交互式终端中，`tt init` 会让你勾选目标平台；如果当前目录还不是就绪的 Git 仓库，也会引导执行 `git init`、配置 `git user.name` 并创建一笔初始空提交。如需非交互初始化，可直接传参，例如 `tt init --yes --claude --codex`（或 `--antigravity`、`--dsh`、`--generic`、`--all`）。
2. 提交生成的项目文件（`git add` 并 `git commit`）。包含本机路径的平台 Hook 文件会通过 `.git/info/exclude` 自动排除，不会进入 Git。
3. 在项目中启动一个**新的代理会话**。如果使用 Codex，请先在 Codex 中运行 `/hooks` 审查并信任项目 Hook。
4. 确认新会话的上下文开头出现 tiny-trellis 状态行：
   ```text
   tiny-trellis: run commands as `<prefix> .trellis/tiny/tt.py <command>`. ...
   ```
   如果没有出现，请在终端中运行 `tt status` 查看工作流状态，以及是否缺少本机 Hook 文件。

## 安装 `tt` 命令（每台机器一次）

克隆 tiny-trellis 后，在仓库目录中运行启动脚本（无需 `pip`，也无需联网下载）：

```bash
git clone <repository url> tiny-trellis
cd tiny-trellis
./bin/tt install
```

在 cmd 或 PowerShell 中，最后一步为 `.\bin\tt install`。

- 默认情况下，`tt install` 会将 `tt.py` 和 `ttlib/` 拷贝到 `~/.tiny-trellis/`（可通过 `--home-dir <folder>` 或 `TT_HOME` 覆盖），同步将 DeepSeek Harness 插件包镜像到 `~/.tiny-trellis/dsh-plugin/`，并将启动脚本写入 `PATH` 目录（Windows 为当前解释器的 `Scripts` 目录，其他系统为 `~/.local/bin`，也可用 `--bin-dir <folder>` 指定）。安装后移动或删除克隆的源码目录不会让 `tt` 失效。
- 如果你需要直接开发或调试 tiny-trellis 本身，可传入 `./bin/tt install --dev`（或 `.\bin\tt install --dev`），使启动脚本直接指向当前源码目录，修改代码或 `git pull` 后立即生效。
- 若启动脚本目录尚未加入 `PATH`，`tt install` 会询问是否添加到用户级 `PATH`（`--add-path` 直接添加不询问，`--no-modify-path` 跳过）。该操作只修改用户级 `PATH`，绝不改动系统级环境变量。
- `tt install` 不会覆盖非自身创建的 `tt` 文件或运行时目录；`tt uninstall` 也只删除自身写入的启动脚本与运行时副本。
- 可通过 `--python <path>` 指定特定的 Python 3.9+ 解释器。若本机未找到 Python 3.9+，启动脚本会给出 https://www.python.org/downloads/ 下载指引。

打开新终端运行 `tt --version` 即可检查是否生效。

## 在项目中初始化

在目标项目根目录运行：

```bash
tt init
```

- **交互模式**：在交互式终端中不带平台参数（且未传 `--yes` 或 `--dry-run`）运行 `tt init` 时，会自动检测本机已安装或仓库中已存在的平台（`PATH` 上的 `claude`、`codex`、`agy`、`dsh`，`$DSH_HOME/profiles`，或已有的 `.claude/`、`.codex/`、`.agents/hooks.json`、`.dsh/`）并打开行内多选复选框（`↑`/`↓` 移动光标、`Space` 勾选/取消、`a` 全选、`Enter` 确认、`Esc` 取消；终端不支持原始模式或设置 `TT_PLAIN_PROMPT=1` 时自动回退到数字序号输入）。首次初始化时，默认预选自动检测结果（未检测到则默认 `Generic`），若目录还不是就绪的 Git 仓库还会引导执行 `git init`、设置 `git user.name` 与创建初始空提交；在已初始化项目中再次运行 `tt init` 时，菜单会标注已启用与本机新检测到的平台并默认预选「已启用 + 本机新检测到」，勾选或取消后回车即可增减最终平台集合（取消某个平台会自动退役备份对应受管技能/审查子代理、摘除 tiny-trellis Hook 条目与 Claude 导入行并在文件变空时删除文件与空目录、同时清理对应已删 Hook 的 `.git/info/exclude` 规则）。
- **非交互参数**：`--claude`、`--codex`、`--antigravity`、`--dsh`、`--generic`、`--all`（全部四个原生平台），以及 `-y` / `--yes`（跳过交互确认直接采用默认项，必要时自动执行 `git init`、按 `USER`/`USERNAME` 设置 `git user.name` 并创建初始空提交）。在非终端环境（或指定 `--yes`）且未传入平台参数时，`tt init` 会采用检测到的平台；若未检测到则默认启用 Claude Code 和 Codex。
- **预览改动**：使用 `--dry-run` 只列出将要写入的内容而不修改文件（要求项目已是包含至少一次提交的 Git 仓库）。
- **已有上游 Trellis**：如果项目已安装上游 Trellis，`init` 会列出迁移计划并询问确认后再继续。详见下方[从 Trellis 迁移](#从-trellis-迁移)。

### 执行 `tt init` 之后

提交生成的项目文件（`.trellis/tiny/`、`.trellis/spec/index.md`、`AGENTS.md`、`.claude/CLAUDE.md`、审查子代理和技能），然后启动一个**新的代理会话**：

- **Claude Code**：Hook 写入 `.claude/settings.local.json`，在新会话中自动生效。
- **Codex**：先在 Codex 中运行 `/hooks` 审查并信任 `.codex/hooks.json`，Hook 才会生效。
- **Antigravity**：Hook 写入 `.agents/hooks.json`，在新会话中自动生效。
- **DeepSeek Harness（`>=0.2.2-rc.5`）**：技能写入 `.dsh/skills/`（优先级高于 `.agents/skills/`，并为 4 个仅用户技能写入 `disable-model-invocation: true`）。将内置 Cordis 插件包（`~/.tiny-trellis/dsh-plugin/`，`--dev` 模式为 `src/ttlib/assets/dsh-plugin/`）在 DeepSeek Harness 中注册一次即可跨项目动态生效：Desktop/Web 界面打开 **Plugins -> Add plugin** 选择该目录，或 CLI 运行 `dsh plugin --profile web add <插件目录>`，也可用 `dsh web --patch <插件目录>/overlay.patch.yml` 零安装临时试用。`tt` 不会自动改动 `$DSH_HOME`，`tt status` 会自动检测挂载状态。
- **通用底座（Generic）**（Cursor、Windsurf、OpenCode 等）：不生成平台 Hook；代理读取 `AGENTS.md` 和 `.agents/skills/`，并按受管块说明自行运行 `.trellis/tiny/tt.py status`。

验证 Hook 生效的方法：确认新会话上下文中出现类似下面的状态行：

```text
tiny-trellis: run commands as `<prefix> .trellis/tiny/tt.py <command>`. No active task.
```

如果未出现，可在终端中运行 `tt status`——它会显示当前工作流状态看板，并在本机缺少本地 Hook 文件时给出提示。

### `init` 会写入哪些文件

| 路径 | 内容 | 是否提交到 Git |
|---|---|---|
| `.trellis/tiny/` | Hook 调用的项目内 CLI 副本、`config.json`（版本与启用平台）及 `manifest.json`（受管文件哈希清单） | 是 |
| `.trellis/tiny/.runtime/`、`.trellis/tiny/.backup-*/` | 本机解释器、Shell 与基线快照；升级时产生的备份 | 否 |
| `.trellis/spec/index.md` | 知识索引模板（仅在该文件不存在时创建） | 是 |
| `AGENTS.md` | 受管块（仅替换开始与结束标记之间的内容） | 是 |
| `.claude/CLAUDE.md` | `@../AGENTS.md` 导入行（若项目根目录已有 `CLAUDE.md`，则在其中写入 `@AGENTS.md`） | 是 |
| `.claude/agents/`、`.codex/agents/` | 审查子代理定义（`tt` 尚未为 Antigravity 安装静态子代理文件，DeepSeek Harness `0.2.2-rc.5` 无静态子代理加载器；两者上 `tt-review` 均使用 `.trellis/tiny/ttlib/assets/reviewer.md`） | 是 |
| `.claude/skills/tt-*/`、`.dsh/skills/tt-*/`、`.agents/skills/tt-*/` | 10 个技能（Claude Code 使用 `.claude/skills/`；DeepSeek Harness 使用 `.dsh/skills/`；Codex、Antigravity 与通用底座共用 `.agents/skills/`） | 是 |
| `.claude/settings.local.json`、`.codex/hooks.json`、`.agents/hooks.json` | 平台 Hook 配置（含本机路径；DeepSeek Harness 改用注册到 DSH 的 `@tiny-trellis/dsh-plugin` 插件包） | 否，通过 `.git/info/exclude` 排除 |

## 协作者与其他机器

由于 Hook 文件包含本机路径且不提交进 Git，团队成员（或你在另一台机器上）拉取已初始化的项目后，按以下三步完成本机配置：

1. 在该机器上安装一次 `tt`（运行 `./bin/tt install` 或 `.\bin\tt install`，详见[安装 `tt` 命令](#安装-tt-命令每台机器一次)）。
2. 克隆该项目仓库。
3. 在项目根目录运行一次 `tt init`，为当前机器生成本地平台 Hook（使用 Codex 时还需运行 `/hooks` 信任 Hook）。

即使在新克隆的仓库里尚未运行 `tt init`，直接运行 `status`、`task`、`check` 或 `finish` 也会自动重建 `.trellis/tiny/.runtime/`（以当前 `HEAD` 建立基线）；不过在运行 `tt init` 写入本机配置之前，原生编辑器 Hook 不会触发。

## 升级项目

先更新本机的 tiny-trellis（在更新后的源码目录运行 `./bin/tt install` 或 `.\bin\tt install`；使用 `--dev` 安装的直接 `git pull`），然后在每个项目中运行：

```bash
tt update
```

（对已安装的项目运行 `tt init` 同样会升级：无平台参数且在交互终端中会弹出平台菜单供增减平台，传入如 `tt init --antigravity` 时则静默增量合并；`tt update` 始终不弹出平台菜单。）

- 由 tiny-trellis 整体写入的文件（`.trellis/tiny/` 下的 CLI 副本、技能、审查子代理）通过 `.trellis/tiny/manifest.json` 记录内容哈希。未改动的文件会在升级前备份到 `.trellis/tiny/.backup-<time>/` 再更新；被手动修改过的文件会让升级停下，直到你明确传入 `--force`（备份后覆盖）或 `--keep`（保留本地修改）。
- 你主动删除的技能或审查子代理文件保持删除状态；被删除的 tiny-trellis 自身代码会自动恢复。旧版本退役的文件会移入备份目录，并清理因此变空的父目录。

## 卸载

要从本机移除全局 `tt` 命令，运行 `tt uninstall`（若安装时自定义过路径，请附加对应的 `--bin-dir`、`--home-dir` 或 `--python`）。它只移除 `tt install` 创建的启动脚本与运行时目录（`~/.tiny-trellis/`），不会改动任何项目文件。

如需从某个项目中移除 tiny-trellis，删除[`init` 会写入哪些文件](#init-会写入哪些文件)表中列出的文件，并移除 `AGENTS.md` 中 `tiny-trellis:begin` 与 `tiny-trellis:end` 之间的受管块即可。

## 从 Trellis 迁移

请先提交或暂存当前未提交的改动，然后像平常一样运行 `tt init`（可用 `tt init --dry-run` 预览，或用 `tt init --migrate` 跳过终端确认）。

迁移过程不会删除任何文件，完全依据上游的 `.trellis/.template-hashes.json`（版本 2）执行：
- 上游安装的文件按原相对路径移入 `.trellis/archive/upstream-<time>/`。
- 从 `.claude/settings.json` 和 `.codex/hooks.json` 中移除清单归属的上游直接 Hook 调用（包括带普通参数或对应上游脚本已缺失的条目），仅对 `.claude/settings.json` 移除清单归属的 `statusLine`（`.codex/hooks.json` 只清理 Hook），并从 `AGENTS.md` 中移除 `TRELLIS:START`…`TRELLIS:END` 受管块；所有摘除的内容都会原样记录在 `MIGRATION.md` 中。仅提及上游脚本或与其他 Shell 命令组合的 Hook（以及 `.claude/settings.json` 中的 `statusLine`）会原样保留，并在 `MIGRATION.md` 的 `Kept for manual review` 节中列出。
- `.trellis/spec/`、`.trellis/tasks/` 和 `.trellis/workspace/` 原地保留，旧任务会自动生成索引文件 `.trellis/spec/upstream-tasks.md`。

## 常用命令

在终端中查看工作流状态：

```bash
tt status
tt task list --all
tt log -n 5
```

由代理调用（或手动通过 `.trellis/tiny/tt.py` 运行）的命令：

```bash
python3 .trellis/tiny/tt.py status
python3 .trellis/tiny/tt.py task new "Retry policy refactor"
python3 .trellis/tiny/tt.py task close 2026-12-01-retry-policy-refactor
python3 .trellis/tiny/tt.py finish --reason "One sentence explaining the change" --verify "python -m unittest discover -s tests" --review self
python3 .trellis/tiny/tt.py check
```

- `finish` 会先运行项目检查，再执行验证命令；任一步骤失败都不会写入日志。仅在没有任何可执行验证（如纯文档改动）时使用 `--no-verify "<reason>"`。
- 日志需要关联任务时，始终传入 `--task <文件名>`，即使它是唯一的活跃任务。不传时，`finish` 只会根据本轮改动过的任务文件推断关联，否则日志不关联任务。
- 关闭 `.trellis/tasks/` 中的任务时，若使用 `--review self` 则必须附带 `--review-waived "<reason>"`（记录已向用户建议 `tt-review` 并确认跳过，或任务放弃无需审查的原因）；小任务和 `tt-continue` 中间轮次无需该参数。
- `finish` 不会执行 `git commit`，只记录当前提交号与工作区快照。

## 技能

`AGENTS.md` 中的受管块只保留每次会话都适用的核心规则，详细操作步骤通过技能按需加载：

| 技能 | 用途 | 触发方式 |
|---|---|---|
| `tt-brainstorm` | 逐个问题澄清有歧义的需求 | 代理自动或用户手动 |
| `tt-task` | 为复杂多步骤或跨会话工作创建任务文件 | 代理自动或用户手动 |
| `tt-continue` | 恢复并按轮更新进行中的任务 | 代理自动或用户手动 |
| `tt-finish` | 收尾已完成的改动，或关闭/放弃任务（关闭任务前强制向用户建议 `tt-review`） | 代理自动或用户手动 |
| `tt-review` | 通过审查子代理对高风险改动执行独立审查 | 代理自动或用户手动 |
| `tt-record` | 将已确认的决定或修复经验记录到 `.trellis/spec/` | 代理自动或用户手动 |
| `tt-digest` | 按主题将旧任务和旧日志整理成当前规范 | 仅用户手动 |
| `tt-bootstrap` | 根据仓库现状编写第一批规范与知识索引 | 仅用户手动 |
| `tt-grillme` | 按决策树逐分支追问方案，直到没有未决项 | 仅用户手动 |
| `tt-status` | 只读查看进行中的任务、未归档改动与最近收尾记录 | 仅用户手动 |

## 项目检查

将 Python 检查脚本放入 `.trellis/tiny/checks/`（以 `_` 开头的文件会被忽略），然后再次运行 `tt init` 注册每轮结束的 `Stop` Hook。

- 通过 `stdin` 接收输入：`{"root": "<project root>", "changed_files": ["<relative path>", ...]}`（自上次 `finish` 以来的全部改动，包含已删除文件）。
- 退出码约定：`0` 表示通过，`1` 表示检查未通过（输出会反馈给代理），其他退出码表示检查脚本自身出错。

## 运行测试

```bash
python -m unittest discover -s tests
```
