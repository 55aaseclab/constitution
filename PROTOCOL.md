# 协作协议

## 新成员入门

本节供已加入 55AA SecLab GitHub 组织的成员使用。macOS 和 Linux 均可配置，
Linux 推荐 Debian 桌面。以下命令在运行 Paseo Agent 的主机上执行。

### 配置 GitHub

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

### 配置模型和命令行 Agent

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

### 安装 Paseo 和协作技能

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

### 接入望海 BitOS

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

### 打开练习仓并检查环境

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

### 完成个人练习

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
   完成[开工检查](#3-执行并验证)后，重新获取个人目标分支，确认远端提交与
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
   [在 Paseo 中协作](#在-paseo-中协作)
3. 在工作区用 `pm-prd-writer` 更新初始 PRD 并确认验收条件，修改程序，测试
   带名字和默认问候两种行为。记录测试结果，推送任务分支，向个人目标分支提
   GitHub PR，在 PR 中链接 Issue 与 BitOS 原卡。
4. 按[评审交接](#github-pr-评审交接)记回 PR 改动链接及待审提交 SHA，取得
   GitHub Review，由获授权的执行人合并到个人目标分支。读回远端交付结果，
   完成 Issue 和 BitOS 原卡的验收结案，核对交付后归档任务工作区并清理已合并
   的任务分支。保留个人目标分支供验收。
   [验收并结案](#5-验收并结案)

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

## 一、通用协作协议

### 1. 提出需求

- 提出人说明预期结果、工作范围和验收标准。项目需求和验收标准以 PRD 为准。
- 仅涉及 PRD 文档时直接修订原文，本步即完成。分工 PRD 记录责任、交付项和验收
  标准。需要实施的变更由对应 Issue 跟进。
- 只读咨询和状态查询可直接回答。
- 每项交付需求对应一个 GitHub Issue。提出人在项目总仓建立或沿用原 Issue，
  写明范围和验收项。项目子仓及章程仓的相关 PR 都关联该 Issue。交付编号由
  项目总仓的记号和 Issue 编号组成，例如 `DEMO#42`。
- 接入 BitOS 的项目，每项实施交付由提出人登记 BitOS 待办，可委托 Agent
  代办。已有 Issue 或待办时沿用原记录。实施交付包括本地模拟、联调和启动供
  验收的服务，也适用于单人和单轮任务。
- 项目需求、设计、部署及验收文档默认写入 `PRD.md` 或 `prd/` 下的分工 PRD。
  只有用户明确要求时才在 PRD 外单独编写项目文档。仓库简介、协作规则入口和发布
  记录按项目仓库的目录约定维护。撰写或修订 PRD 时使用项目指定的技能。项目文档
  保留已确认的需求、交付结果和验收标准。

### 2. 确认分工

- 提出人明确交办，执行人确认承担任务。确认执行人、交付范围和验收标准后开工。
  提出人负责验收，也可指定他人。提出、执行和验收可由同一人承担。需要独立验收
  时，按适用的评审要求确定验收人。
- 多人分工时，在原 Issue 或待办记录每项交付的执行人、依赖和交接方式。交接人
  留下已完成的结果、当前提交、待办和阻塞，接手人确认后接续原记录。
- 开工时在原待办写明各阶段负责人、进展回写责任和本次交付需记录的节点。无待办
  时写在原 Issue。
- 多人协作的实施变更在工作分支上进行。在原 Issue 或待办记录目标仓库、合并
  目标分支、建分支所用的基线引用及工作分支。沿用已有任务 worktree 时，核对
  来源仓库、基线、分支和未提交内容。委托 Agent 时，在该 worktree 启动并交代
  范围与验收项。使用 Paseo 时，按[在 Paseo 中协作](#在-paseo-中协作)安排分工。

### 3. 执行并验证

- **开工检查。** 创建实施 worktree、委托执行 Agent、修改交付文件、安装依赖或
  启动测试服务前，确认原 Issue 已登记且分工已明确。接入 BitOS 的项目，还
  须按第二部分读回同一交付的任务为「进行中」。检查未通过时停在开工前，说明
  缺项。开工前可以查阅规则、仓库状态和已有记录，以及办理登记和分工。
  只读咨询和仅涉及 PRD 文档的修订沿用第 1 步。
- 执行人决定约定范围内的做法并验证结果。需要调整范围时，回到第 1 步由提出人
  确认。成员可委托 Agent 执行和验证，任务负责人仍对交付负责。
- 阶段有可核对的结果或状态变化时，由负责回写的执行人及时写入原待办，无待办
  时写入原 Issue。节点包括开工或交接、候选提交或 PR 待评审、验证或评审结论、
  跨仓交付中的合并，以及发现或解除阻塞。写明实际结果、可用凭证和下一步或
  待确认项，并在开始依赖该节点的下一阶段前写入。同一阶段的节点可合并记录。
  随实际情况更新待办状态和阻塞，按需记录排期、依赖和交付顺序。
- 写入或读回失败时，向任务负责人说明实际阻塞。重试写入前先核对原记录，避免
  重复。恢复后按事实补记，有据可查时注明实际发生时间。

### 4. 提交交付结果

- 执行人在原 Issue 记录交付结果和验证依据，Agent 执行时可回交结果。涉及具体
  PRD 条目时，在 Issue 附上固定到提交的条目链接。
- 通过 PR 交付时，PR 写明实际变更与验证结果，并关联原 Issue。
- 多人协作的实施变更由工作分支向约定的目标分支提 PR。按仓库要求完成验证和
  评审后，由获授权的执行人合并。需要独立评审时，由指定评审人提交意见。
- 账号、财务与凭据原件存放在相应业务系统。

#### GitHub PR 评审交接

1. PR 准备好后，执行人将按分工指定的评审人、PR 改动链接和待审提交的完整
   SHA 写入 BitOS 原卡的「待解决」或进展，并通知评审人。无 BitOS 原卡时，
   记录在原 Issue。
2. 评审人针对待审提交在 GitHub 发布 PR Review，写明通过或需修改的结论及具体
   意见。评审人与 PR 作者使用同一 GitHub 账号且仓库规则允许时，用 Review
   的 `Comment` 记录评审结论。仓库要求独立批准时，由符合仓库规则的账号批准。
3. 合并前，执行人或主 Agent 从 GitHub 读回评审人、结论、评审对应提交的
   完整 SHA 和评审链接，记回原卡，无原卡时记回原 Issue。
4. PR head 或目标分支基线变化后，执行人重新核对 PR 改动、发行版本和验证
   结果是否仍适用，必要时更新待合并提交。已审范围内的内容有变时，将新提交
   重新送审。若仅因并行交付更新基线或发行号，执行人或主 Agent 核对已审内容
   一致，将核对结果、原评审链接和当前 head 的完整 SHA 记回原卡或原 Issue。
   按分工需要独立复核时，由复核人确认并记录结论。
   分支保护仍要求重新批准时，按仓库规则取得批准后再合并。
5. 确认 PR 当前 head 是评审通过或按上一步确认的提交后，由获授权的执行人
   按核对的 head 合并。

### 5. 验收并结案

- 验收人按约定标准核对结果。同一人兼任执行和验收时，自己按标准核对。
- 验收人对照开工时约定的节点和执行中实际发生的适用节点，核对原待办或原 Issue
  的进展、凭证和交接记录。缺项由负责回写的执行人或主 Agent 按事实补齐，记录
  齐备后方可结案。
- 项目总仓采用本次章程修订时，按[规则修订](#规则修订)核对原工作区的适用性
  及同步验收记录。
- 需要补正时，说明未达到的验收项，回到第 3 步。验收通过后，验收人在项目
  总仓的原 Issue 记录结论、相关 PR 和验证依据，关闭 Issue 并读回确认。
  已有 BitOS 待办时同步结案。
- 合并后从远端读回目标分支，核对交付提交或合并结果已进入目标分支。清理前
  检查任务 worktree 是否有未提交内容、任务分支是否有未交付变更。相关内容
  均已交付或确认可丢弃后，归档本次任务创建的所有工作区，并清理任务
  worktree 和已合并的任务分支。

#### 在 Paseo 中协作

1. 通过第 3 步的开工检查后，用 Paseo 从已核对的来源仓库和基线引用创建
   所需的 worktree。下面的示例从远端跟踪分支 `origin/main` 创建工作分支。

   ```sh
   paseo workspace create --path /path/to/source-repo \
     --isolation worktree --mode branch-off --new-branch task-42 --base origin/main
   ```

2. 创建或核对任务分支及其 worktree 后，主 Agent 在该 worktree 对应的 Paseo
   任务工作区启动一组执行和复核 Agent，明确各阶段负责人、回写责任、需记录的
   节点、交付范围、验收项和交接方式。
   使用 Paseo MCP 的 `create_agent` 时，为组内各 Agent 传入同一个
   `workspaceId`、委托内容及 `notifyOnFinish: true`。委托内容附上原
   Issue 和适用的 BitOS 卡号。受托 Agent 首次执行前也须通过开工检查。
   只读咨询和仅涉及 PRD 文档的修订按「提出需求」中的例外处理。
   主 Agent 负责委派、协调和监督，交办后可在主会话继续其他任务。阶段交接时，
   受托 Agent 主动向主 Agent 报告进展记录和凭证。收到交接、准备启动下一阶段
   或验收时，主 Agent 核对原待办的进展，无待办时核对原 Issue。缺记录时，
   由实际执行人补齐，或由主 Agent 根据已有事实代记，避免重复记录同一事实。
   核对齐备后再推进依赖该节点的阶段。收到完成通知后，主 Agent 按约定组织
   评审、验收与收尾。
3. 章程修订并由项目总仓采用时，主 Agent 为章程仓和项目总仓分别安排独立的
   Paseo 工作区，每个工作区各设一名执行 Agent 和一名复核 Agent。
   - 章程组的执行 Agent 负责修订、验证和提交，复核 Agent 检查规则与证据。
   - 总仓组的执行 Agent 负责固定已合并的章程提交、同步总仓版本并做集成验证，
     复核 Agent 核对固定提交和验证结果。总仓组可提前准备，从远端目标分支
     读回并确认章程合并后的完整提交 SHA 后再接入。

   两组沿用同一原 Issue 及适用的 BitOS 原卡。章程组向总仓组交接从远端读回的
   完整合并提交 SHA 和验证结果，由主 Agent 监督交接及收尾。
4. 完成第 5 步的核对后，用 Paseo 逐一归档本次任务创建的工作区，包括未绑定
   worktree 的工作区。归档本地工作区时保留底层目录和文件。对于 Paseo 管理
   的 worktree，归档最后一个使用该检出的工作区后，Paseo 会清理该检出。
   若 Agent 正在任务工作区执行，先报告交付结果，再由接收通知的 Agent
   执行归档。将示例中的 `wks_example` 替换为任务工作区 ID。

   ```sh
   paseo workspace archive wks_example
   ```

5. 主 Agent 创建或发现任务专用的临时项目登记时，在对应主机用
   `paseo project ls --json` 查找登记，核对主机、项目 ID、登记的根目录及其
   对应的来源仓库。完成交付、归档任务工作区并清理已合并的任务分支后，用
   Paseo MCP 的 `list_workspaces` 查询同一主机的工作区，传入该主机的
   `serverId` 和 `includeBackground: true`。按返回的 `projectId` 确认该登记
   下已无任何活动工作区后，才在同一主机用 `paseo project delete <project-id>`
   移除该登记，保留底层目录和 Git 仓库。
   在同一主机再次运行 `paseo project ls --json`，确认该项目 ID 已移除，并
   核对底层目录和 Git 仓库仍可访问。普通项目登记应保留。

接入自动开工检查时，由执行入口读取原 Issue 和适用的 BitOS 卡片，并根据
第 3 步的条件决定是否放行。缺少记录、状态不符或读取失败时，拦截实施操作，
返回缺项和应补办的步骤。只读准备与登记入口可继续使用。

### 项目总仓与项目子仓

项目总仓的 README、AGENTS 和 CLAUDE 统一使用章程模板，只填写预留字段。
组织共用准则在章程仓修订，各项目通过固定章程提交采用。

#### 创建项目总仓

从章程 README 复制创建指令。Agent 收到填好的指令后，读取本仓四份规则，
从第 1 步开始执行。[建仓提示词](README.md#快速开始)

项目总仓维护总需求、跨仓交付顺序、集成验收和发行记录。目录约定如下。

```text
项目总仓/
├── README.md                 项目简介与使用入口
├── AGENTS.md / CLAUDE.md      按所用工具配置规则入口
├── project.json              生成项目说明和规则入口的项目参数
├── PRD.md                    总需求与验收标准
├── prd/                      按需存放分工 PRD
├── VERSION                   发行时记录当前版本
├── CHANGELOG.md              发行时记录版本变更
├── .gitmodules               记录子模块路径和来源
└── third_party/
    ├── constitution/         固定到指定提交的章程仓
    └── <项目子仓名>/           以子模块引入的项目子仓
```

1. 用 `gh auth status --hostname github.com` 核对认证。按创建指令检查目标
   组织、仓库名、可见范围、默认分支和交付记号。创建 GitHub 仓库和本地工作区。
   仓库已存在时核对归属和已有内容，再从相应步骤接续。
2. 在总仓建立或沿用建仓 Issue，留存验收项。按需配置 BitOS 团队和项目，关联
   对应任务。写入初始 PRD、`VERSION` 和发布记录。
3. 把已发布的章程提交固定为 `third_party/constitution`，填写项目参数并生成
   文件。[接入章程和生成模板](#接入章程和生成模板)
4. 发布总仓默认分支。用全新递归克隆核对固定的子模块和 README 的使用步骤，
   将仓库链接、交付提交与验证结果写回 Issue，按第 5 步验收。

#### 接入章程和生成模板

1. 在总仓根目录添加章程子模块，检出选定的已发布提交，并固定到总仓。

   ```sh
   gh auth setup-git
   git submodule add -b main https://github.com/55aaseclab/constitution.git \
     third_party/constitution
   ```

2. 复制项目参数模板后，填写介绍、交付记号、PRD 技能、子模块用途及使用方式。
   接入 BitOS 时填写 MCP 地址、团队和项目。子模块路径和发行分支从
   `.gitmodules` 读取。

   ```sh
   cp -n third_party/constitution/templates/project.json.example project.json
   ```

3. 填完参数后生成并检查 README、AGENTS 和 CLAUDE。提交参数和生成文件。
   `--check` 同时核对 `VERSION`、总 PRD 首部的「总仓版本」和
   `CHANGELOG.md` 的最新发行标题。

   ```sh
   python3 third_party/constitution/scripts/project_docs.py
   python3 third_party/constitution/scripts/project_docs.py --check
   ```

已接入的项目从全新检出运行 `git submodule update --init --recursive`，取得总仓
固定的章程和其他子模块。

#### 维护项目总仓

1. 更新项目说明时修改模板参数并重新生成文件。提交前用模板脚本的 `--check`
   核对三个文件。项目需求、设计及部署随总 PRD 或分工 PRD 维护。
2. 在发行提交同步更新 `VERSION`、总 PRD 和 `CHANGELOG.md`。总 PRD 只显示
   总仓版本。整合分支或 worktree 时，以目标分支的当前发行版递增一次 PATCH。
3. 按跨仓交付流程验证子模块来源、固定提交和集成结果，记录可核对的发布证据。

##### 更新总仓 README

> 按章程模板更新当前总仓 README，把「要改的内容」填入 `project.json` 的对应
> 字段，重新生成文件并运行 `--check`。

#### 创建项目子仓

> 按协作协议为 `组织/总仓` 创建并接入子仓 `组织/子仓`，交付记号为
> `记号`，可见范围为「私有或公开」，发行分支为 `分支`，用途为「用途」。

1. 按创建指令核对 GitHub 认证、子仓职责、归属、可见范围、发行分支和维护人。
   在总仓建立或沿用交付 Issue，再创建独立子仓。子仓 PR 关联总仓 Issue，
   沿用同一个交付编号。
2. 在子仓提交实现、使用说明及适用的验证，发布可获取的提交。
3. 按跨仓交付流程在总仓通过 `.gitmodules` 和 gitlink 引入子仓，更新总仓的
   子模块说明并验证递归克隆。

#### 维护项目子仓

项目子仓维护各自的实现、数据和测试，目录结构和发行规则以各项目子仓的约定为准。

1. 在子仓完成变更、验证和发行。仓库地址或发行分支变更时核对总仓配置。
2. 总仓按跨仓交付流程采用新提交。多个子仓协同时，在原 Issue 记录交付顺序和
   各仓的提交或 PR，并在总仓执行集成验收。

#### 跨仓交付流程

1. 在项目子仓提交、验证和发布，从上游发行分支核对可获取的完整提交 SHA。
2. 在项目总仓更新子模块指针，记录相关 PR 或完整提交 SHA。
3. 用全新递归克隆核对总仓待发行提交的 `.gitmodules`、固定提交和实际检出。
   完成适用的集成验收后发行总仓。

### 规则修订

1. 在发起修订的项目总仓建立或沿用 Issue，说明变更原因、适用范围和影响。
   章程仓的 PR 关联该 Issue。开工时，在原待办或原 Issue 记录发起任务且
   交付后会继续使用的项目总仓原工作区、路径及工作分支。若从其他仓库发起，
   确认发起修订的项目总仓是否有这样的工作区。确无此类工作区时记录原因，
   第 4 步和第 5 步的本地同步及读回验收仅适用于已确认的原工作区。
2. 由对应规则的负责人评审，评审通过后合入。更新章程时同步递增 `VERSION`
   和 README 版本。版本采用「主版本.次版本.修订版本」，依次用于不兼容变更、
   兼容新增和勘误澄清。递增某一级时，后续各级归零。
3. 发起修订的项目总仓按[跨仓交付流程](#跨仓交付流程)采用已合并的章程
   提交。从总仓远端目标分支读回采用提交及其固定的章程完整 SHA，核对递归
   检出中的章程实际提交、`VERSION`、项目约定及集成验证结果。
4. 远端采用后、结案前，由主 Agent 回到开工记录的原工作区核对路径和工作
   分支并同步章程。同步前核对总仓与章程子模块的提交、分支和工作树状态，
   包括总仓当前提交和暂存区中的章程 gitlink、子模块实际 HEAD，以及两仓
   的暂存、未暂存、未跟踪内容和涉及章程路径或子模块配置的本地独有提交。
   将两个 gitlink 指向的章程提交和子模块实际 HEAD 分别与目标章程比较，
   确认目标章程是否包含这些提交的历史。
   - 章程引用或检出含目标未包含的本地独有提交，或章程路径、子模块配置
     存在本地改动或冲突时，先保留现场并确认能否安全处置。无法安全同步
     时，在原待办或原 Issue 记录阻塞、处置状态和接续办法，保持验收未完成。
   - 可安全快进时，将原总仓分支快进到远端已验收的采用提交，并按其固定
     的 SHA 更新章程子模块。
   - 原总仓有本地独有提交或其他未提交改动时，如可保全这些提交和改动，
     可只将原总仓的章程 gitlink 和实际子模块检出同步到已验证的 SHA。
     当前提交的 gitlink 需要更新时，创建仅含该路径的本地提交，保留
     其他路径的暂存状态。
5. 主 Agent 从原工作区读回总仓当前提交和暂存区固定的章程完整 SHA，以及
   子模块实际 HEAD 的完整 SHA 和工作树中的 `VERSION`。所有 SHA 和版本
   须与第 3 步的远端验收目标一致。在原待办或原 Issue 记录工作区、路径、
   分支、远端采用提交、读回值及验证结果。原工作区验收以该工作区的实际
   读回值为准。适用项完成后，按通用协议第 5 步结案。
   其他采用该规则的仓库核对引用提交及本地约定。

## 二、BitOS 操作协议

Agent 通过已接入的 BitOS MCP 操作任务。使用项目约定的服务器和连接，并用
`whoami` 核对团队和操作身份。BitOS 卡号用于 MCP 调用。卡片标题采用
「交付编号 + 标题」，例如 `DEMO#42 更新主页`。

1. **登记待办。** 通过 `list_tasks` 核对原 Issue 是否已有卡。有卡时沿用原卡。
   提出人或受托 Agent 用 `create_task` 建卡，记录提出人、需求、待定事项和
   Issue 链接，并把卡号或链接写回 Issue。项目按交付范围组织，可按工作方向设
   子项目。项目已定、子项目待定的任务放在「默认」，归属明确后移动原卡。
   创建结果不明时，按 Issue 链接查完所有相关页。找到一张就沿用，找到多张则
   确认原卡。只有能确认原请求结束且未创建时，才重试。
2. **确认分工。** 在原卡写明执行人、验收人、各阶段负责人、回写责任和需记录的
   节点。由对交付负责的成员担任卡片负责人。成员可委托自己的 Agent 领取并执行
   任务。
3. **开工并更新进展。** 待开始时，将准备事项记在任务说明或待解决项。写入进展
   会自动使待开始的任务变为进行中。执行人确认开工后用 `update_task` 开始任务。
   受托 Agent 可按授权更新。Agent 在开工、恢复执行或开始下一项交付前，须用
   `tasks_get` 读回原卡，核对项目、交付编号和 Issue 链接，确认状态为「进行中」、
   当前工作在委托范围内，且约定的前置条件已满足。卡片缺失、无法读回或条件未
   满足时，回到相应步骤补齐。执行时按需用 `update_task` 更新状态与阻塞。
   按通用协议的时点用 `add_task_progress` 将节点的实际进展写入原卡，并用
   `tasks_get` 读回确认。写入或读回失败时按通用协议说明阻塞、重试和核对。
   核对节点时，若近期进展未包含所需记录，用 `list_tasks` 按原卡 `id` 和
   `progress=all` 查阅完整进展。必要时将返回的 `nextCursor` 传给 `cursor`
   继续查阅。
   多人更新原卡时，把读回的版本作为 `expectedVersion`。冲突后回读最新值，
   再更新受影响的字段。
4. **提交交付结果。** 在原卡附上 Issue 和交付证据。涉及具体 PRD 条目时，附上
   固定到提交的条目链接。采用 PR 交付时，在 PR 中注明卡号或链接。
   评审交接与结果回写按[通用协议第 4 步](#github-pr-评审交接)执行。
5. **验收并结案。** 验收人读回原卡，按通用协议核对适用节点的进展记录并把
   结论写回原卡。需要补正时回到执行。验收通过且记录齐备后，用 `update_task`
   将原卡设为「已完成」，并读回确认。若结案中断，按原 Issue 的验收结论读回
   两边状态，补齐尚未完成的更新。
