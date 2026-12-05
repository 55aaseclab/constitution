# 55AA SecLab Constitution

当前版本 `2.0.0`。[VERSION](VERSION)

章程仓维护 55AA SecLab 的基础规则，供各项目、部门负责人和 Agent 在分工、决策、
交付和验收时使用。

## 章程仓目录

- `README.md` 说明章程的用途和接入方式。
- 工作与验证按通用原则执行。[通用原则](GENERAL_PRINCIPLES.md)
- 开工前按组织章程确认所承担的角色与职责。[组织章程](BYLAWS.md)
- 协作协议规定项目总仓目录，以及 PRD、GitHub、BitOS 和跨仓交付流程。
  [协作协议](PROTOCOL.md)
- `VERSION` 记录当前版本，`templates/` 存放项目规则入口模板。

## 在项目中使用

在项目总仓根目录把章程仓添加到 `third_party/constitution`，并在项目提交中固定
子模块版本。

```sh
git submodule add -b main git@github.com:55aaseclab/constitution.git \
  third_party/constitution
```

已接入的项目在新检出后初始化子模块。

```sh
git submodule update --init --recursive
```

在项目总仓根目录复制对应模板。两个模板都引用章程仓的 README、通用原则、组织
章程和协作协议。已有同名文件的项目可以把模板的「组织规则」一节合入现有文件。

### Codex 与 OpenCode

创建 `AGENTS.md`。模板要求 Agent 在开工前读取链接的四份文件。
[AGENTS.md 模板](templates/AGENTS.md.example)

```sh
cp -n third_party/constitution/templates/AGENTS.md.example AGENTS.md
```

### Claude Code

创建 `CLAUDE.md`。模板使用 `@路径` 导入四份文件。
[CLAUDE.md 模板](templates/CLAUDE.md.example)

```sh
cp -n third_party/constitution/templates/CLAUDE.md.example CLAUDE.md
```

### 更新章程

共用规则的修订提交到章程仓。项目总仓选定新版本后更新子模块指针，并核对该版本
与本地约定的组合。

## 版本维护

版本号采用 `主版本.次版本.修订版本`。主版本用于不兼容的规则变更，次版本用于
兼容的规则新增，修订版本用于勘误和澄清。递增某一级时，后续各级归零。

每次更新章程仓内容时递增版本号，并同步更新 `VERSION` 和 README 中的版本。
