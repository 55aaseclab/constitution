# 55AA SecLab Constitution

55AA SecLab 的组织章程与协作规则。

章程供组织成员和 Agent 在分工、交付和验收时使用。当前版本为 `4.5.0`。
[工作原则](GENERAL_PRINCIPLES.md#调查验证) · [角色与授权](BYLAWS.md#角色与授权)

## 快速开始

### 新成员入门

本节供已加入 55AA SecLab GitHub 组织的成员使用。macOS 和 Linux 均可配置，
Linux 推荐 Debian 桌面。以下命令在运行 Paseo Agent 的主机上执行。

#### 配置 GitHub

1. 安装 Git、GitHub CLI 和 Python 3。Debian 可按 GitHub CLI 官方说明添加软件
   源后用 APT 安装，macOS 可用 Homebrew 安装。
   [GitHub CLI 安装说明][gh-install]
2. 登录 GitHub 并配置 HTTPS Git 凭据。确认当前账号能访问项目私有仓库。

   ```sh
   gh auth login --hostname github.com
   gh auth status --hostname github.com
   gh auth setup-git --hostname github.com
   gh repo view 55aaseclab/hello55aaseclab --json viewerPermission
   ```

3. 练习需由维护者授予该仓的 `WRITE` 或更高权限，供学员创建个人分支并推送。
   如果任一层 `.gitmodules` 使用 SSH URL，先把本机 SSH 公钥加到同一 GitHub
   账号，再用 `ssh -T git@github.com` 核对 GitHub 返回的账号名，并对相应
   子仓的 SSH URL 运行 `git ls-remote <子仓 SSH URL> HEAD` 核对读权限。
   `gh auth setup-git` 配置的是 HTTPS 凭据。

#### 配置模型和命令行 Agent

在 [55AA LLM][llm-signup] 注册，领取免费额度，创建个人 API key，并联系管理员
调整分组。向管理员确认分组可用的模型 ID。按所选客户端的安装文档安装 Codex
或 Claude Code。凭据通过主机上的个人环境或凭据管理器注入，不写入项目配置、
命令历史、对话或任务记录。[Codex 安装][codex-cli] · [Claude Code 安装][claude-setup]

- **Codex**。在用户配置 `~/.codex/config.toml` 中合并以下字段，替换模型 ID，
  并为 Codex 进程设置 `AA55_LLM_API_KEY`。先在终端运行
  `codex exec '只回复 onboarding-ok'`，确认收到回复。

  ```toml
  model = "替换为分组可用的模型 ID"
  model_provider = "aa55"

  [model_providers.aa55]
  name = "55AA LLM"
  base_url = "https://llm.55aaseclab.com/v1"
  env_key = "AA55_LLM_API_KEY"
  wire_api = "responses"
  ```

  [Codex 配置参考][codex-config]
- **Claude Code**。为 Claude Code 进程设置
  `ANTHROPIC_BASE_URL=https://llm.55aaseclab.com`，将 API key 作为
  `ANTHROPIC_AUTH_TOKEN` 注入。先在终端运行
  `claude -p --model '<分组可用的模型 ID>' '只回复 onboarding-ok'`，
  确认收到回复。Paseo 中选择同一模型。
  [Claude Code 网关配置][claude-gateway]

#### 安装 Paseo 和协作技能

1. 从官方下载页安装 Paseo Desktop。macOS 选择与芯片架构匹配的安装包，Debian
   桌面（amd64）从最新发行版下载 `Paseo-<版本>-amd64.deb`，在下载目录用
   `sudo apt install ./Paseo-<版本>-amd64.deb` 安装，替换为实际文件名。
   [下载 Paseo][paseo-download] · [最新发行版][paseo-release]
2. 让 `paseo` CLI 在 `PATH` 中可用，运行 `paseo --version` 核对。
   可把 Desktop 随附 CLI 的 `resources/bin` 目录加入 `PATH`，在 macOS
   对应 `/Applications/Paseo.app/Contents/Resources/bin`。也可在已安装
   Node.js 和 npm 的主机运行 `npm install -g @getpaseo/cli`。Desktop
   自带并启动 daemon。
   [Paseo 安装说明][paseo-install]
3. 在 Paseo 主机设置的 **Tools & prompts → Paseo skills** 安装 `paseo`。
   也可用 `npx skills add getpaseo/paseo` 并选择 `paseo` 及所用客户端。
   [Paseo Skill 安装说明][paseo-skills]
4. 必装完整的 `pm-prd-writer`。克隆 [55aaseclab/pm-skills][pm-skills]，
   把 `pm-prd-writer/` 整个复制到所用客户端的用户技能目录。Codex 使用
   `~/.agents/skills/`，Claude Code 使用 `~/.claude/skills/`。确认安装
   目录中同时有 `SKILL.md` 和 `references/prd-template.md`。

#### 接入望海 BitOS

1. 注册望海 BitOS，通过[团队入口][bitos-team]加入或切换到 `55aaseclab`
   （团队 ID 为 `t32f819b3`）。在团队内的「我的 Agent」获取个人 Agent
   Token。为客户端进程注入环境变量 `BITOS_WANGHAI_TOKEN`，值为该 Token。
2. 按所用客户端添加 MCP。Claude 命令中的单引号应原样保留，客户端连接时
   从环境读取变量。命令和配置只含变量名。

   ```sh
   # Codex
   codex mcp add bitos_wanghai --url https://wanghai.jianxiaoyitech.com/mcp \
     --bearer-token-env-var BITOS_WANGHAI_TOKEN

   # Claude Code
   claude mcp add --transport http --scope user bitos_wanghai \
     https://wanghai.jianxiaoyitech.com/mcp \
     --header 'Authorization: Bearer ${BITOS_WANGHAI_TOKEN}'
   ```

   [Codex MCP][codex-mcp] · [Claude Code MCP][claude-mcp]
3. 让 Paseo 所在主机的登录 Shell 加载客户端路径和凭据环境。可在用户的登录
   Shell 配置中加载个人凭据管理器，或读取仅自己可读写的本机文件（权限
   `0600`）。macOS 和 Linux 的 Desktop 启动时读取登录 Shell 环境。仅在
   已打开的终端临时 `export`，变量只传给该终端启动的进程。完成配置后，
   在没有执行中任务时退出并重新打开 Desktop，再创建 GUI Agent 核对。
   只报告变量是否可用，保留凭据值在本机。
   [Paseo 的登录 Shell 环境][paseo-env]

#### 打开练习仓并检查环境

从终端递归克隆已创建的私有练习仓，再进入项目目录打开 Desktop。

```sh
gh repo clone 55aaseclab/hello55aaseclab -- \
  --branch v0.1.0 --recurse-submodules
cd hello55aaseclab
paseo .
```

在终端运行 `pwd -P`，核对 Desktop 窗口中当前项目的目录为该练习仓。
验收时记录操作系统、Desktop 和 CLI 版本及窗口显示的项目路径。

在练习仓的 Desktop 工作区创建一个使用已配置客户端的 Agent。让它读取
`AGENTS.md`（Claude Code 也读 `CLAUDE.md`）和
`third_party/constitution/` 中固定的四份章程，确认可加载 `pm-prd-writer`
及其 PRD 模板，然后运行以下基线命令。收到该 Agent 的回复后再继续。

```sh
python3 hello.py
python3 -m unittest discover -s tests
```

让同一个 GUI Agent 调用望海 MCP 的 `whoami`，核对操作人是本人、团队为
`55aaseclab`（`t32f819b3`）。在下文练习卡上用 `tasks_get` 验证读取，
用 `add_task_progress` 写入该练习的开工或验证进展，再用 `tasks_get` 读回。
将模型回复、技能、测试及 BitOS 读写结果记入自己的练习卡。

#### 完成个人练习

练习目标是为 `hello.py` 添加可选的名字参数。提供名字时在问候中包含该名字，
省略参数时保留默认问候。先与练习验收人确认验收标准和评审分工。

1. 每名学员从固定标签 `v0.1.0` 建立独立的远端 PR 目标分支。将下列
   `your-github-login` 替换为自己的 GitHub 登录名，并为新练习填写未使用的
   轮次编号。目标分支已经合并练习变更时，另选轮次。

   ```sh
   learner=your-github-login
   round=01
   target="onboarding/$learner/$round"
   (
     set -e
     target_ref="refs/heads/$target"
     baseline_sha=$(git rev-parse --verify 'v0.1.0^{commit}')
     existing=$(git ls-remote --heads origin "$target_ref")
     if [ -n "$existing" ]; then
       printf '%s\n' '目标分支已存在，请另选轮次。' >&2
       exit 1
     fi
     if ! pushed=$(git push --porcelain --force-with-lease="${target_ref}:" \
       origin "${baseline_sha}:$target_ref"); then
       printf '%s\n' "$pushed" >&2
       exit 1
     fi
     printf '%s\n' "$pushed" | grep '^\*' >/dev/null || {
       printf '%s\n' '本次未创建新目标分支，请另选轮次。' >&2
       exit 1
     }
     printf '%s\n' "$baseline_sha"
   )
   ```

   命令成功后再登记 Issue 和原卡。记录命令输出的基线提交 SHA。

2. 在练习仓建立 GitHub Issue，以 `HELLO#<Issue编号>` 为交付编号，在 BitOS
   的 `hello55aaseclab` 项目登记或沿用原卡。可在 BitOS 网页登记。
   若 Agent 的 `create_task` 返回权限预览，
   由成员本人在 BitOS 内批准。记录目标分支、标签对应的完整提交 SHA、任务
   分支、执行人、评审人和验收人，关联 Issue 与卡。用 GUI Agent 调用
   `tasks_get` 读回原卡，开始任务后再次读回，确认状态为「进行中」。
   完成[开工检查](PROTOCOL.md#3-执行并验证)后，重新获取个人目标分支，确认远端提交与
   固定标签相同再创建 Paseo worktree。下例沿用上一步的 Shell 变量。

   ```sh
   (
     set -e
     baseline_sha=$(git rev-parse --verify 'v0.1.0^{commit}')
     git fetch origin "refs/heads/${target}:refs/remotes/origin/$target"
     target_sha=$(git rev-parse --verify "refs/remotes/origin/$target^{commit}")
     if [ "$target_sha" != "$baseline_sha" ]; then
       printf '%s\n' '目标分支已偏离 v0.1.0，请另选轮次。' >&2
       exit 1
     fi
     paseo workspace create --path . --isolation worktree --mode branch-off \
       --new-branch "${target}-greeting" --base "origin/$target"
   )
   ```
   [在 Paseo 中协作](PROTOCOL.md#在-paseo-中协作)
3. 在工作区用 `pm-prd-writer` 更新初始 PRD 并确认验收条件，修改程序，测试
   带名字和默认问候两种行为。记录测试结果，推送任务分支，向个人目标分支提
   GitHub PR，在 PR 中链接 Issue 与 BitOS 原卡。
4. 按[评审交接](PROTOCOL.md#github-pr-评审交接)记回 PR 改动链接及待审提交 SHA，取得
   GitHub Review，由获授权的执行人合并到个人目标分支。读回远端交付结果，
   完成 Issue 和 BitOS 原卡的验收结案，核对交付后归档任务工作区并清理已合并
   的任务分支。保留个人目标分支供验收。
   [验收并结案](PROTOCOL.md#5-验收并结案)

[gh-install]: https://github.com/cli/cli/blob/trunk/docs/install_linux.md
[llm-signup]: https://llm.55aaseclab.com/sign-up?aff=cLhP
[codex-cli]: https://developers.openai.com/codex/cli
[codex-config]: https://developers.openai.com/codex/config-reference
[codex-mcp]: https://developers.openai.com/codex/mcp
[claude-setup]: https://code.claude.com/docs/en/setup
[claude-gateway]: https://code.claude.com/docs/en/llm-gateway-connect
[claude-mcp]: https://code.claude.com/docs/en/mcp
[paseo-download]: https://paseo.sh/download
[paseo-release]: https://github.com/getpaseo/paseo/releases/latest
[paseo-install]: https://paseo.sh/docs
[paseo-skills]: https://paseo.sh/docs/skills
[paseo-env]: https://paseo.sh/docs/troubleshooting#why-paseos-environment-can-differ-from-your-terminal
[pm-skills]: https://github.com/55aaseclab/pm-skills
[bitos-team]: https://wanghai.jianxiaoyitech.com/switch?team=t32f819b3

### 创建新项目

按[配置 GitHub](README.md#配置-github)完成登录和凭据设置，确认当前账号有权在
目标组织创建仓库。填好下面的参数后，把整句话复制给 Agent。

> 请读取 https://github.com/55aaseclab/constitution 的组织规则，
> 按「创建项目总仓」创建 `组织/总仓`，交付记号为 `记号`，可见范围为「私有或公开」，
> 默认分支为 `分支`，项目用途为「用途」。

[创建总仓](PROTOCOL.md#创建项目总仓) · [创建子仓](PROTOCOL.md#创建项目子仓) ·
[更新 README](PROTOCOL.md#更新总仓-readme)

## 贡献

在项目总仓登记规则修订，章程仓的 PR 关联原 Issue。
[修订流程](PROTOCOL.md#规则修订) · [Paseo 协作](PROTOCOL.md#在-paseo-中协作)
