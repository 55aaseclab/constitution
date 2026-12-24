# 55AA SecLab Constitution

55AA SecLab 的组织章程与协作规则。

章程供组织成员和 Agent 在分工、验证和交付时使用。当前版本为 `5.0.0`。
[工作原则](GENERAL_PRINCIPLES.md#调查验证) · [角色与授权](BYLAWS.md#角色与授权) ·
[委托流程](BYLAWS.md#委托)

## 快速开始

[新成员入门](README.md#新成员入门) · [创建新项目](README.md#创建新项目)

### 新成员入门

本节供已加入 55AA SecLab GitHub 组织的成员使用。macOS 和 Debian 13 都在
运行 Agent 的主机终端执行以下命令。

#### 安装基础工具

**Debian**

```sh
sudo apt update &&
  sudo apt install git gh python3 curl ca-certificates &&
  nvm_installer=$(mktemp) &&
  curl -fsSLo "$nvm_installer" \
    https://raw.githubusercontent.com/nvm-sh/nvm/v0.41.0/install.sh &&
  bash "$nvm_installer" &&
  rm -f "$nvm_installer" &&
  export NVM_DIR="${NVM_DIR:-${XDG_CONFIG_HOME:+$XDG_CONFIG_HOME/nvm}}" &&
  export NVM_DIR="${NVM_DIR:-$HOME/.nvm}" &&
  . "$NVM_DIR/nvm.sh" &&
  nvm install 24 &&
  node --version &&
  npm --version
```

**macOS（使用 Homebrew）**

```sh
brew install git gh python node &&
  node --version &&
  npm --version
```

[Homebrew 安装][homebrew]

#### 配置模型

通过邀请链接注册 `55aallmgateway`，领取免费额度并联系管理员调整分组。
[55aallmgateway 邀请链接][llm-signup]

在运行 Agent 的主机上按官方文档安装并配置 Codex 或 Claude Code，在终端确认
客户端能回复。
[55aallmgateway 官方文档][llm-docs]

#### 安装并启动 Paseo CLI

```sh
npm install -g @getpaseo/cli &&
  paseo --version &&
  paseo start &&
  paseo daemon status
```

在同一台电脑下载并打开 Paseo Desktop，选择本机，接入刚启动的 daemon。
[Paseo Desktop 下载][paseo-download]

远程办公时，先在手机上安装 Paseo App，再在电脑上运行 `paseo daemon pair`。
按提示确认后，用手机 App 扫描终端里的二维码完成配对。电脑和 daemon 保持运行，
即可在手机上查看 Agent 的进度、继续交办任务。
[Paseo App 下载][paseo-download]

#### 安装 Skills

在运行 Agent 的主机上，从任意已有目录执行下面的命令。使用 Claude Code 时，
把 `--provider codex` 改为 `--provider claude`。

```sh
paseo run --provider codex '请为当前客户端安装 getpaseo/paseo 的 paseo Skill
和 55aaseclab/pm-skills 的完整 pm-prd-writer。确认两项 Skill 可加载，
并检查 pm-prd-writer 的 SKILL.md 和 references/prd-template.md 都能读取。
若需重开会话才能加载，请告诉我如何核对。'
```

#### 打开练习仓

先在运行 Agent 的主机上克隆练习仓和它固定的章程，记下输出的目录路径。

~~~sh
git clone --branch v0.1.0 --recurse-submodules \
  https://github.com/55aaseclab/hello55aaseclab.git &&
  cd hello55aaseclab && pwd -P
~~~

打开 Paseo Desktop。在已连接的本机添加上面的练习目录，创建工作区时选择
**Project directory**。在该工作区新建 Agent 会话，选用已配置的 Codex 或
Claude Code，把下面的提示词发给它。

> 请读取 AGENTS.md 和其中列出的四份章程，确认 paseo Skill 和 pm-prd-writer
> 可加载，并运行练习仓的基线测试。

#### 接入望海 BitOS

1. 注册望海 BitOS，通过团队入口加入或切换到 `55aaseclab`，在「我的 Agent」
   获取本人的 Agent Token。
   [55aaseclab 团队入口][bitos-team] · [望海 BitOS MCP][bitos-mcp]
2. 在同一个 Paseo 工作区新建终端标签页，运行下面的命令。按提示粘贴一次
   Token，终端会显示临时凭据文件的路径。

   ~~~sh
   (
     set -e
     bitos_token_file=$(mktemp "${TMPDIR:-/tmp}/bitos-token.XXXXXXXX")
     trap 'rm -- "$bitos_token_file"' EXIT
     trap 'exit 1' HUP INT TERM
     python3 -c '
   import getpass
   import sys
   import warnings
   from pathlib import Path

   warnings.simplefilter("error", getpass.GetPassWarning)
   try:
       token = getpass.getpass("BitOS Agent Token: ").strip()
   except getpass.GetPassWarning:
       raise SystemExit("请在支持隐藏输入的交互终端运行此命令")
   if not token:
       raise SystemExit("请输入 Token")
   Path(sys.argv[1]).write_text(token, encoding="utf-8")
   ' "$bitos_token_file" || exit "$?"
     printf '临时凭据文件路径：%s\n' "$bitos_token_file"
     printf 'Agent 完成配置后，回到这里按回车清理文件。取消时按 Ctrl+C。'
     IFS= read -r acknowledgment || exit "$?"
   )
   ~~~

3. 保持终端标签页打开。切回 Agent 会话，将下面的提示词中「凭据文件路径」
   换成终端显示的路径，再发送。

   > 请从练习仓 AGENTS.md 获取 BitOS MCP 地址，再用本机进程从
   > 「凭据文件路径」读取凭据并完成配置。
   >
   > **凭据值留在本机，工具输出只报告配置结果。**
   >
   > 保存配置后告诉我可以清理临时文件，再用 whoami 核对
   > 我的账号和 55aaseclab 团队（t32f819b3）。如需重开会话，请在这个
   > Paseo 工作区的新会话中完成身份核对。

4. Agent 确认配置已保存后，切回终端按回车清理临时文件。

#### 配置 GitHub

在练习工作区的终端标签页登录 GitHub，并配置 HTTPS Git 凭据。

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

在 Paseo Desktop 的练习 Agent 会话中发送下面的任务。

> 带我按章程完成一次简版鹈鹕练习。在练习仓新增单文件 `pelican.svg`，画一只
> 骑自行车的鹈鹕。用 Python 解析 SVG，并运行练习仓的基线测试。
>
> 先在练习仓登记或沿用 GitHub Issue 和 BitOS 项目 `hello55aaseclab` 的
> 原卡，互相链接。请和我确认执行人和评审人，记录本轮目标分支、任务
> 分支和 `v0.1.0` 的完整提交 SHA。把原卡设为「进行中」并读回，按协议完成
> 开工检查。写入一次开工进展并读回。若 BitOS 返回权限预览，请告诉我在 BitOS 确认。
>
> 用当前 GitHub 账号和未使用的轮次建立个人目标分支
> `onboarding/<账号>/<轮次>`。只在远端分支不存在时从 `v0.1.0` 创建，使用
> 预期远端引用不存在的 Git lease 防止并发抢占。若未成功新建，另选轮次并更新
> 原卡。创建 Paseo worktree 前
> 重新确认目标分支仍指向标签。用 `pm-prd-writer` 在任务分支更新 `PRD.md`，
> 把问候参数的旧示例替换为本轮验证项，再实现和验证 SVG。
>
> 推送前确认当前分支与原卡登记的本轮任务分支一致。向本轮个人目标分支开
> PR，把评审人、GitHub 改动页（`/files`）、完整待审 SHA 和验证结果写入原卡
> 并读回。等评审人在 GitHub 留下针对当前提交的通过结论，读回评审链接与 SHA
> 并写入原卡，由获授权的执行人合并。
> 核对远端合并结果，按协议记录验证结果，清理工作区后结案，保留个人目标分支。

在 Paseo Desktop 跟进 Agent 的进度，并核对三个交付节点。

- **Paseo** 在独立 worktree 中实现并验证 SVG，交付核对后归档。
- **GitHub** Issue 关联 PR，Review 对应待审提交，合并落在个人目标分支。
- **BitOS** 原卡在交付和资源收尾后结案，进展可读回 PR、待审提交及评审结果。

[开工检查](PROTOCOL.md#3-执行并验证) ·
[在 Paseo 中协作](PROTOCOL.md#在-paseo-中协作) ·
[评审交接](PROTOCOL.md#github-pr-评审交接) ·
[收尾并结案](PROTOCOL.md#5-收尾并结案)

[homebrew]: https://brew.sh/zh-cn/
[llm-signup]: https://llm.55aaseclab.com/sign-up?aff=cLhP
[llm-docs]: https://docs.55aaseclab.com/zh/
[paseo-download]: https://paseo.sh/download
[bitos-team]: https://wanghai.jianxiaoyitech.com/switch?team=t32f819b3
[bitos-mcp]: https://wanghai.jianxiaoyitech.com/mcp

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
