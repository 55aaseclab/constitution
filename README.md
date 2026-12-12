# 55AA SecLab Constitution

55AA SecLab 的组织章程与协作规则。

章程供组织成员和 Agent 在分工、交付和验收时使用。当前版本为 `4.5.0`。
[工作原则](GENERAL_PRINCIPLES.md#调查验证) · [角色与授权](BYLAWS.md#角色与授权)

## 快速开始

[新成员入门](README.md#新成员入门) · [创建新项目](README.md#创建新项目)

### 新成员入门

本节供已加入 55AA SecLab GitHub 组织的成员使用。macOS 和 Linux 均可使用，
Linux 以下以 Debian 13 桌面（amd64）为例。命令在 Paseo Agent 所在主机执行。

#### 安装基础工具

**Debian**

```sh
sudo apt update && sudo apt install git gh python3 curl
```

**macOS（使用 Homebrew）**

```sh
brew install git gh python
```

[Homebrew 安装][homebrew]

#### 配置模型

在 [55AA LLM][llm-signup] 注册并领取免费额度，联系管理员调整分组。按网关文档
安装和配置 Codex 或 Claude Code，在终端确认客户端能回复后再继续。
[55AA LLM 网关文档][llm-docs]

#### 安装 Paseo Desktop 和 CLI

**Debian 桌面（amd64）**

```sh
paseo_version=0.21.1
paseo_deb="Paseo-$paseo_version-amd64.deb"
paseo_release="https://github.com/getpaseo/paseo/releases/download/v$paseo_version"
curl -fLO "$paseo_release/$paseo_deb" &&
  sudo apt install "./$paseo_deb" libasound2t64 &&
  export PATH="/opt/Paseo/resources/bin:$PATH" &&
  paseo --version
```

[Paseo 官方发行版][paseo-release]

**macOS**

```sh
brew install --cask paseo && paseo --version
```

Homebrew 会链接 Desktop 内置 CLI。macOS 的内置 CLI 位于
`/Applications/Paseo.app/Contents/Resources/bin/paseo`。Debian 的新终端
找不到 `paseo` 时，重新执行上面的 `export PATH=...`。

#### 安装协作技能

以下命令安装 `paseo` 和完整的 `pm-prd-writer`。使用 Claude Code 时，把第一行
改为 `skill_dir="$HOME/.claude/skills"`。

```sh
skill_dir="$HOME/.agents/skills"
(
  set -e
  skill_sources=$(mktemp -d)
  trap 'rm -rf "$skill_sources"' EXIT
  git clone --depth 1 https://github.com/getpaseo/paseo.git "$skill_sources/paseo"
  git clone --depth 1 https://github.com/55aaseclab/pm-skills.git "$skill_sources/pm-skills"
  mkdir -p "$skill_dir"
  cp -R "$skill_sources/paseo/skills/paseo" "$skill_dir/"
  cp -R "$skill_sources/pm-skills/pm-prd-writer" "$skill_dir/"
  test -f "$skill_dir/pm-prd-writer/SKILL.md"
  test -f "$skill_dir/pm-prd-writer/references/prd-template.md"
)
```

#### 打开练习仓

通过公开 HTTPS 地址检出固定的 `v0.1.0` 和章程子模块。

```sh
git clone --branch v0.1.0 --recurse-submodules \
  https://github.com/55aaseclab/hello55aaseclab.git &&
  cd hello55aaseclab && paseo .
```

运行 `pwd -P`，核对 Desktop 窗口中当前项目的目录。记录操作系统、Desktop
和 CLI 版本及项目路径。在该工作区新建一个使用已配置模型的 Agent，确认能
回复。让它读取 `AGENTS.md`（Claude Code 也读 `CLAUDE.md`）及
`third_party/constitution/` 中的四份章程，确认 `pm-prd-writer` 及其 PRD
模板都能读取，然后运行基线命令。

```sh
python3 hello.py
python3 -m unittest discover -s tests
```

#### 接入望海 BitOS

1. 注册望海 BitOS，通过团队入口加入或切换到 `55aaseclab`，在「我的 Agent」
   获取本人的 Agent Token。[55aaseclab 团队入口][bitos-team]
2. 在刚创建的 Paseo Agent 私聊中发送下方提示词，替换最后一行的占位符。
   真实 Token 只交给自己的 Agent，避免写入仓库、Issue 或任务进展。

   > 用下方的个人 Agent Token，为当前使用的 Codex 或 Claude Code 配置望海
   > MCP，地址是 https://wanghai.jianxiaoyitech.com/mcp。将凭据保存在本机
   > 用户配置或个人凭据管理器，在回复和日志中隐藏令牌值。连接后请调用
   > `whoami`，确认是我的账号及 `55aaseclab` 团队（`t32f819b3`）。如果客户端
   > 需要重新启动才能加载配置，请告诉我在当前工作区重开哪个会话。
   >
   > 个人 Agent Token = [在私聊里替换为你的 Token]

#### 配置 GitHub

准备推送个人分支、提交 Issue 或开 PR 时，登录 GitHub 并配置 HTTPS Git 凭据。

```sh
gh auth login --hostname github.com
gh auth status --hostname github.com
gh auth setup-git --hostname github.com
```

练习仓维护者需授予你 `WRITE` 或更高权限。开练前用下列命令核对。

```sh
gh repo view 55aaseclab/hello55aaseclab --json viewerPermission
```

#### 完成个人练习

练习目标是为 `hello.py` 添加可选的名字参数。提供名字时在问候中包含该名字，
省略参数时保留默认问候。先与练习验收人确认验收标准和评审分工。

1. 每名学员从固定标签 `v0.1.0` 建立独立的远端 PR 目标分支。为新练习
   设置未使用的轮次编号。命令使用当前登录的 GitHub 账号。

   ```sh
   round=01
   (
     set -e
     learner=$(gh api user --jq .login)
     test -n "$learner"
     target="onboarding/$learner/$round"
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

2. 在练习仓运行 `gh issue create` 建立 Issue，以 `HELLO#<Issue编号>` 为
   交付编号，在 BitOS 的 `hello55aaseclab` 项目登记或沿用原卡。可在 BitOS
   网页登记。若 `create_task` 返回权限预览，由成员本人在 BitOS 内批准。
   记录目标分支、标签的完整提交 SHA、任务分支、执行人、评审人和验收人，
   关联 Issue 与卡。让接入 BitOS 的 Paseo Agent 用 `tasks_get` 读回原卡，
   开始任务后再次读回，确认状态为「进行中」。用 `add_task_progress` 写入
   模型回复、技能和基线测试结果，再用 `tasks_get` 读回以验证写入。
   完成[开工检查](PROTOCOL.md#3-执行并验证)后，重新获取个人目标分支，
   确认远端提交与固定标签相同再创建 worktree。沿用上一步设置的轮次。

   ```sh
   (
     set -e
     learner=$(gh api user --jq .login)
     test -n "$learner"
     target="onboarding/$learner/${round:?请先设置轮次}"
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
   带名字和默认问候两种行为。提交改动后，在任务 worktree 的终端推送分支并提
   PR。在 PR 中记录测试结果并链接 Issue 与 BitOS 原卡。

   ```sh
   (
     set -e
     test "$(git config --get remote.origin.url)" = \
       "https://github.com/55aaseclab/hello55aaseclab.git"
     learner=$(gh api user --jq .login)
     test -n "$learner"
     work_branch=$(git branch --show-current)
     case "$work_branch" in
       onboarding/"$learner"/?*-greeting) ;;
       *) printf '%s\n' '请切换到本次练习的任务 worktree。' >&2; exit 1 ;;
     esac
     git push -u origin "$work_branch"
     gh pr create --repo 55aaseclab/hello55aaseclab \
       --base "${work_branch%-greeting}" --head "$work_branch"
   )
   ```
4. 按[评审交接](PROTOCOL.md#github-pr-评审交接)记回 PR 改动链接及待审提交 SHA，取得
   GitHub Review，由获授权的执行人合并到个人目标分支。读回远端交付结果，
   完成 Issue 和 BitOS 原卡的验收结案，核对交付后归档任务工作区并清理已合并
   的任务分支。保留个人目标分支供验收。
   [验收并结案](PROTOCOL.md#5-验收并结案)

[homebrew]: https://brew.sh/zh-cn/
[llm-signup]: https://llm.55aaseclab.com/sign-up?aff=cLhP
[llm-docs]: https://docs.55aaseclab.com/zh/
[paseo-release]: https://github.com/getpaseo/paseo/releases/latest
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
