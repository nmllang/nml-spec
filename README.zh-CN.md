# nml-spec

[English](README.md) | 简体中文

NML（Numerical PDE Modeling Language，数值 PDE 建模语言）是一门面向偏微分方程数值求解的建模语言。它让研究者用材料属性、方程和求解步骤描述物理问题，把数学模型与特定后端生成的代码分开，使读者可以直接核对数学含义。本仓库收录 NML 语言规范：v0.5 规范草案与 v0.6 概念工作稿。

## NML 解决什么问题

偏微分方程的求解路径通常是：从几何、材料、载荷和边界条件写出数学模型，再由数值求解器把它转换为离散空间和代数系统。这条路径上，数学形式、计算资源、数值算法和执行流程往往分散在不同程序与文档里，难以互相核对。

NML 为这条路径提供一套统一的建模语言，让四类内容可以在同一份源程序中表达：

- `formula`：域公式，描述弱形式与材料、参数；
- `model`：模型，组织未知量、系数与对应关系；
- `algorithm`：算法，描述单元核、积分与求解流程；
- `workflow`：工作流，组织完整执行步骤。

语言规范只规定与目标语言、后端和离散方法无关的 NML 语义；具体后端的代码生成与工具链行为由其他项目负责。

## NML 与 NForge

NML 是一门开放的语言规范，本仓库只收录规范文档，不提供实现或软件产品。NForge 是遵循 NML 规范的产品：一个面向专业物理计算的软件生成平台，由三个发行组件构成。

- **NForge Core**：实现 NML 的校验与构建，把 NML 项目转换为求解器代码。
- **NForge Studio**：桌面建模环境，用于编写和管理 NML 模型，并调用 Core 完成生成。
- **NForge Cloud**：账号服务与产品分发入口，提供注册和下载 Studio 的渠道。

规范与实现分离：NML 定义语言语义，NForge 是在该语义上构建的产品。本仓库规范面向所有 NML 实现者，不绑定于任何特定产品；文中涉及工具链的描述只说明分工边界，不构成对 NForge 功能的规范性定义。需要上手建模时，请到 [NForge Cloud](https://nforge.cn/) 获取 Studio。

## 本仓库内容

- `versions/v0.5/`：v0.5 规范站点源码，发布到 `https://spec.nml-lang.org/v0.5/`。这是已收录的规范文档集：主规范（语言规范、EBNF）、说明性文档（标准库参考）、数据格式（前处理数据文件格式）以及术语规范。
- `docs/`：开发版站点源码，面向 v0.6 概念工作稿，目标地址 `https://spec.nml-lang.org/dev/`；当前只做构建校验，不发布。
- `scripts/migrate_spec.py`：从旧版规范文档生成带 frontmatter 与标题锚点的站点页面，并产出 `redirects.csv`、`SHA256SUMS.txt`。

## 从哪里开始读

- 要查某条规则怎么写：从 [v0.5 语言规范](https://spec.nml-lang.org/v0.5/language-spec/) 的"范围与符合性"和"词法"开始，语法以 [EBNF 规范](https://spec.nml-lang.org/v0.5/ebnf/) 为唯一来源。
- 要系统学习语言与求解：阅读[《NML 理论与实践》教程](https://book.nml-lang.org/)。
- 要理解术语口径：以 [NML 术语与用语规范](https://spec.nml-lang.org/v0.5/terminology/) 为准。
- 要搭建环境、构建或校验站点：见 [DEVELOPMENT.md](DEVELOPMENT.md)。

## 许可证

版权所有 (c) 2026 NewtonRank (理秩科技)。

- 本仓库的文档、规范正文与示例采用[知识共享署名 4.0 国际许可协议（CC BY 4.0）](https://creativecommons.org/licenses/by/4.0/)，见 [LICENSE](LICENSE)；在署名前提下允许共享与改编（含商用）。
- `scripts/` 下的工具与脚本采用 [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0)，见 [LICENSE-CODE](LICENSE-CODE) 与 [scripts/NOTICE](scripts/NOTICE)。
- 第三方资源保留各自原许可。
