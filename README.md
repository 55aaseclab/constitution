# 55AA SecLab Constitution

55AA SecLab 的组织章程与协作规则。

章程供组织成员和 Agent 在分工、交付和验收时使用。当前版本为 `4.5.0`。
[工作原则](GENERAL_PRINCIPLES.md#调查验证) · [角色与授权](BYLAWS.md#角色与授权)

## 快速开始

[新成员入门](README.md#新成员入门) · [创建新项目](README.md#创建新项目)

### 新成员入门

本节供已加入 55AA SecLab GitHub 组织的成员使用。在 macOS 上通过 Paseo
Desktop 操作。Agent 可运行在本机，也可运行在通过 SSH 连接的 Debian 13 主机。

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

#### 安装 Paseo 并选择主机

在 macOS 下载并安装 Paseo Desktop。[Paseo 官方下载][paseo-download]

在运行 Agent 的主机上用 npm 安装 Paseo CLI。CLI 需要 Node.js 22.16.0 或
更新版本。

```sh
npm install -g @getpaseo/cli && paseo --version
```

使用 macOS 本机时，打开 Desktop 并选择本机。使用 Debian 时，先在 Debian
终端启动并检查服务。

```sh
paseo start && paseo daemon status
```

在 Mac 终端确认 `ssh user@host` 可用密钥或 SSH Agent 登录，替换为实际账号
和主机名。打开 Desktop 的 **Settings → Add host → Remote SSH**，输入
`ssh://user@host` 并连接。默认通过 SSH 访问 Debian 上的
`127.0.0.1:6767`。自定义 SSH 或服务端口时按官方说明填写。
[Paseo SSH 连接][paseo-ssh]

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

在运行 Agent 的主机上通过公开 HTTPS 地址检出固定的 `v0.1.0` 和章程
子模块，记录项目的绝对路径。

```sh
git clone --branch v0.1.0 --recurse-submodules \
  https://github.com/55aaseclab/hello55aaseclab.git &&
  cd hello55aaseclab && pwd -P
```

使用 macOS 本机时，在该目录运行 `paseo .`。使用 Debian 时，在 Mac 上的
Paseo Desktop 选中已连接的 Debian 主机，再打开上述远端项目路径。
确认 Desktop 显示的是所选主机上的练习仓，记录操作系统、Desktop 和 CLI
版本及项目路径。在该工作区新建 Agent，确认模型能回复。让 Agent 读取
`AGENTS.md`（使用 Claude Code 时也读 `CLAUDE.md`）和
`third_party/constitution/` 中固定的四份章程，并确认两项 Skill 可用。

#### 接入望海 BitOS

1. 注册望海 BitOS，通过团队入口加入或切换到 `55aaseclab`，在「我的 Agent」
   获取本人的 Agent Token。[55aaseclab 团队入口][bitos-team]
2. 把下方提示词复制到刚创建的 Paseo Agent 私聊。等 Agent 准备好项目终端的
   隐藏输入后，在终端粘贴一次个人 Token 并按回车。

   > 请在 Paseo 项目终端准备不会回显的输入，等我粘贴个人 BitOS Agent Token。
   > 用本机凭据配置为当前客户端连接 https://wanghai.jianxiaoyitech.com/mcp，
   > 凭据值留在本机，回复和日志只报告配置结果。配置生效后调用 `whoami`，
   > 核对是我的账号及 `55aaseclab` 团队（`t32f819b3`）。若需重开会话，请
   > 告诉我何时重开，并在配置生效的项目会话里核对身份。

#### 配置 GitHub

准备推送个人分支、提交 Issue 或开 PR 时，在运行 Agent 的主机上登录 GitHub，
并配置 HTTPS Git 凭据。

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

把下面的任务交给 Agent。练习的目标是看一次协作协议如何执行。

> 带我按章程完成一次简版鹈鹕练习。在练习仓新增单文件 `pelican.svg`，画一只
> 骑自行车的鹈鹕，并在浏览器中打开验证。
>
> 先在练习仓登记或沿用 GitHub Issue 和 BitOS 项目 `hello55aaseclab` 的
> 原卡，互相链接。请和我确认执行人、评审人及验收人，记录本轮目标分支、任务
> 分支和 `v0.1.0` 的完整提交 SHA。把原卡设为「进行中」并读回，按协议完成
> 开工检查。写入一次开工进展并读回。若 BitOS 返回权限预览，请告诉我在网页确认。
>
> 用当前 GitHub 账号和未使用的轮次建立个人目标分支
> `onboarding/<账号>/<轮次>`。只在远端分支不存在时从 `v0.1.0` 创建，使用
> 预期远端引用不存在的 Git lease 防止并发抢占。若未成功新建，另选轮次并更新
> 原卡。创建 Paseo worktree 前
> 重新确认目标分支仍指向标签。用 `pm-prd-writer` 在任务分支更新 `PRD.md`，
> 把问候参数的旧示例替换为本轮验收项，再实现和验证 SVG。
>
> 推送前确认当前分支与原卡登记的本轮任务分支一致。向本轮个人目标分支开
> PR，把评审人、GitHub 改动页（`/files`）、完整待审 SHA 和验证结果写入原卡
> 并读回。等评审人在 GitHub 留下针对当前提交的通过结论，读回评审链接与 SHA
> 并写入原卡，由获授权的执行人合并。
> 核对远端合并结果，按协议完成验收、结案和工作区清理，保留个人目标分支。

观察练习过程中的三个节点。

- **Paseo** 在独立 worktree 中实现并打开 SVG，验收后归档。
- **GitHub** Issue 关联 PR，Review 对应待审提交，合并落在个人目标分支。
- **BitOS** 原卡从进行中到验收结案，进展可读回 PR、待审提交及评审结果。

[开工检查](PROTOCOL.md#3-执行并验证) ·
[在 Paseo 中协作](PROTOCOL.md#在-paseo-中协作) ·
[评审交接](PROTOCOL.md#github-pr-评审交接) ·
[验收并结案](PROTOCOL.md#5-验收并结案)

[homebrew]: https://brew.sh/zh-cn/
[llm-signup]: https://llm.55aaseclab.com/sign-up?aff=cLhP
[llm-docs]: https://docs.55aaseclab.com/zh/
[paseo-download]: https://paseo.sh/download
[paseo-ssh]: https://paseo.sh/docs/connectivity#ssh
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
