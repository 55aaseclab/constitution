# 组织章程

55AA SecLab 按 55AA安全实验室、创业运营中心（VOC）和共享支持中心（SSC）
三个部门分工。
部门负责人统筹本部门的职责和交付，并协调跨部门事项。

## 角色与授权

- 每个 Agent 开工前须明确本次承担的角色、职责和预期交付，并按已确定的分工
  开展工作。
- 角色可以组合。55AA安全实验室负责人统筹各学校角色，也可以按任务单独指派
  「学校-项目」等角色。
- 角色可以拆分。拆分时明确每个角色负责的事项和授权。例如，两名出纳可以分别
  办理报销和开票付款。

## 跨部门审批

跨部门委托采用审批流程时，发起部门和承接部门明确审批人、办理人和办结条件。
各环节使用同一审批记录。

1. 发起人提交事项、所需交付、相关材料和期望完成时间。
2. 承接部门的审批人确认是否接单。接单时明确办理人、交付范围和完成时间。
   需要补充材料或无法承接时，在审批记录中说明原因。
3. 办理人按约定办理，在审批记录中回填结果和可核对的凭证。约定需验收的事项
   由指定验收人确认后办结。

## 委托

委托条目按「编号-委托名称」登记。55AA安全实验室向创业运营中心（VOC）交办
事项，须按对应委托流程提单。各委托的表单、办理节点和办结条件以本仓模板为准，
审批系统按模板配置。

- [WF001-学术宣传发布委托](workflows/WF001.md)用于发布已确认可公开的定稿。
- [WF009-学术宣传物料制作委托](workflows/WF009.md)用于制作宣传海报、各渠道文案等物料。

已有可公开定稿时可直接发起 WF001。经 WF009 交付物料后，如需委托发布，
由学校-宣传确认拟发布材料可公开，另行发起 WF001，并附 WF009 记录链接。

团队成员可向共享支持中心（SSC）发起以下委托。真实申请材料、凭证和回执只留在业务系统。

- [WF010-开票委托](workflows/WF010.md)由支持-出纳接单并办理。
- [WF011-资产新增委托](workflows/WF011.md)由支持-维护接单并办理。
- [WF012-报销委托](workflows/WF012.md)由支持-出纳接单并办理。
- [WF013-劳务发放审批](workflows/WF013.md)由支持-出纳接单并办理。
- [WF014-合同制作和审批](workflows/WF014.md)由支持-法务接单并办理。
- [WF015-月度做账审批](workflows/WF015.md)由模板直接指定负责人审批并办理。

## 55AA安全实验室

- **学校-规划**制定研究方向和预算。
- **学校-搞钱**争取研究经费。
- **学校-培养**管理学生培养过程。
- **学校-教学**负责教学工作。
- **学校-服务**承担学院、EPFL 和科学共同体的服务工作。
- **学校-宣传**宣传研究成果和学术活动。
  学术宣传可委托创业运营中心（VOC）办理。[委托](#委托)
- **学校-协调**协调 VOC 和 SSC 负责人。
- **学校-项目**负责研究项目从 0 到 1 的工作，并管理后续外包执行。

## 创业运营中心（VOC）

创业运营中心服务 55AA 自有项目。

### 经营分工

- **产销-投资**负责投资分析，协调产品、工程、市场及跨部门协作。评估项目投入、
  回收条件和止损点，可用 [Investor Skill][investor-skill]。
  负责股权分配，统筹融资文件的起草和修订。
- **产销-工程**负责硬件、软件及其他成果的工程化、设计、交互和维护。
  评估方案的工程可行性、交付工作量和维护成本。
  开发使用 Paseo，并按 `paseo` Skill 操作。
  [在 Paseo 中协作](PROTOCOL.md#在-paseo-中协作)
- **产销-市场**负责产品推广、私域维护、客户反馈、成交回款和外部合作网络。
  结合客户反馈、渠道表现和成交证据，判断如何验证需求和方案。

各角色按事项需要参与，明确的执行事项由主办人直接推进。每个项目设一名 VOC
对接人组织交付，可由主办人兼任。对接人汇总各方判断的依据，说明可选方案、成本
和结果的不确定性，由项目负责人做经营取舍。用自有项目的实际交付验证协作和
AI 改造效果，并沉淀可复用的流程和验收标准。

### 市场工具

**中国市场**

- **网站 SEO**用 EveryInfra 的 `seo-suite`，按中文市场指南处理百度标题、
  爬虫可访问性、中文内容和国内 AI 搜索，用百度搜索资源平台核对收录和搜索表现。
  [EveryInfra][everyinfra] · [中文市场指南][everyinfra-zh] ·
  [百度搜索资源平台][baidu-search]
- **多平台内容**用基于 OpenClaw 的 Easel 做选题、排期、制作、发布和复盘。
  文档列出小红书、抖音、快手、B 站、知乎、微信公众号、微信视频号、今日头条、
  掘金和 X。Easel 支持人工审核发布，小红书可预览后由人工提交。
  [Easel][easel] · [人工发布流程][easel-manual]
- **微博与批量分发**可用小贝做微博视频分发和国内平台获客。已有图文或视频时，
  可用 `social-auto-upload` 批量分发，按各平台能力矩阵核对账号和内容格式。
  [小贝][xiaobei] · [social-auto-upload][social-auto-upload]

**海外市场**

- **网站 SEO 与社媒**共用 Corey Haines 的 Marketing Skills。`seo-audit`
  审计抓取、收录和页面，`social` 用于 X、LinkedIn、Instagram、TikTok 和
  Facebook 的内容与排期，`video` 用于 YouTube 等平台的视频内容，
  `community-marketing` 用于 Reddit、Discord 等社区。
  [Marketing Skills][marketing-skills] · [Skill 目录][marketing-skills-list]
- **统一排期、发布和数据读回**可接 Postiz，通过后台或 MCP 接入 X、LinkedIn、
  Instagram、TikTok、Facebook、YouTube、Reddit、Pinterest、Threads 等渠道。
  按平台及应用授权核对发布和数据能力。
  [Postiz][postiz] · [MCP][postiz-mcp]
- **独立站经营**沿用 Afa DTC，覆盖选品、利润、转化、留存、库存和履约。
  `afa-social` 可用于 DTC 品牌的内容日历和用户生成内容。
  [Afa DTC][afa-dtc] · [afa-social][afa-social]

**跨市场内容备选**

`self-media-content-workflow` 可在 Codex 中将同一选题改写为小红书、微信、X、
Reddit 和 YouTube 的平台稿，并复盘内容表现。文档列出的上传范围为 YouTube、
抖音、微信视频号、小红书，以及微信公众号草稿。
[自媒体内容工作流][self-media-content-workflow]

[investor-skill]: https://github.com/55aaseclab/investor-skill
[everyinfra]: https://github.com/everyinfra/seo-skills
[everyinfra-zh]:
  https://github.com/everyinfra/seo-skills/blob/main/skills/seo-suite/references/markets/zh.md
[baidu-search]: https://ziyuan.baidu.com/
[easel]: https://github.com/ZJU-REAL/Easel
[easel-manual]:
  https://github.com/ZJU-REAL/Easel/blob/main/docs/manual-publishing.md
[xiaobei]: https://github.com/TeamWiseFlow/xiaobei
[social-auto-upload]: https://github.com/dreammis/social-auto-upload
[marketing-skills]: https://github.com/coreyhaines31/marketingskills
[marketing-skills-list]:
  https://github.com/coreyhaines31/marketingskills/tree/main/skills
[postiz]: https://github.com/gitroomhq/postiz-app
[postiz-mcp]: https://postiz.com/mcp
[afa-dtc]: https://github.com/afadtc/afa-dtc-skills
[afa-social]: https://github.com/afadtc/afa-dtc-skills/tree/main/skills/afa-social
[self-media-content-workflow]:
  https://github.com/yanhua1010/self-media-content-workflow

## 共享支持中心（SSC）

- **支持-行政**负责注册公司及后续事务，包括公司设立、变更、年报、注销
  和证照事务。负责管理制度的制定和修订。
- **支持-出纳**负责报销、开票、付款和月度做账资料交接。会计记账由外包会计负责。
  主办财务税务工作，跟进税务申报、缴税、清税注销和回执收取。
  专业税务事项由外包会计或税务服务方按委托范围办理。
  [WF010-开票委托](workflows/WF010.md)
  [WF012-报销委托](workflows/WF012.md)
  [WF013-劳务发放审批](workflows/WF013.md)
  [WF015-月度做账审批](workflows/WF015.md)
- **支持-法务**负责合同制作和审批，提供与交易关联的合同凭证。
  负责商标保护。
  律师服务由外包律师提供。
  [WF014-合同制作和审批](workflows/WF014.md)
- **支持-人事**负责招聘、入离职、转正调动、薪资考勤、合同、假期和员工关怀，
  提供已确认的工资、社保和公积金明细。
  负责员工管理和薪酬绩效工作。
- **支持-维护**负责组织软硬件资产的新增、领用、归还、移交、验证、
  续费和停用。
  [WF011-资产新增委托](workflows/WF011.md)
  维护工作使用 Paseo，并按 `paseo` Skill 操作。
  [在 Paseo 中协作](PROTOCOL.md#在-paseo-中协作)
- **支持-运维**是程序员角色，负责组织内部系统和工具的开发、测试、部署及运行
  监控，排查系统故障并修复软件缺陷。
