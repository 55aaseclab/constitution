# 55AA SecLab Constitution

本仓维护 55AA SecLab 的基础规则，供各项目、部门负责人和 Agent 在分工、决策、
交付和验收时使用。

## 读哪份文件

- 工作与验证按通用原则执行。[通用原则](GENERAL_PRINCIPLES.md)
- 开工前按组织章程确认所承担的角色与职责。[组织章程](BYLAWS.md)
- 按协作协议记录 PRD、GitHub、BitOS 和跨仓交付。[协作协议](PROTOCOL.md)

## 在项目中使用

项目可以把本仓作为 Git 子模块并固定到具体提交，在项目的 `AGENTS.md` 中说明
采用的规则和本项目的具体分工。检出项目后，在项目根目录初始化子模块。

```sh
git submodule update --init --recursive
```

共用规则的修订提交到本仓。项目在选定新版本后更新子模块指针，并核对该版本与
本地约定的组合。
