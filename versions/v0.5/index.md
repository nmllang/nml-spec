---
id: v0.5-index
title: NML规范总览
status: draft
nml_version: '0.5'
updated: '2026-09-14'
canonical: /v0.5/
translation: false
---

# NML v0.5-draft 文档集

状态：草案
基线：NML v0.5-draft
更新时间：2026-09-14

> 目录结构按标准编程语言规范层次组织的**六份已收录文档与一份索引**（另有两份指南筹备中）；已接受的修订均已并入正文。
>
> 注：`matstate` **退役**本身是已接受的修订（诊断码 `E-MATSTATE-REMOVED`，见语言规范 §4.4），不是被否决项。

## 1. 文档集目录大纲 {#spec-1-文档集目录大纲}

按编程语言规范（参考 Fortran / Rust / Swift / Julia 等的典型层次）的层次组织如下：

| # | 文档 | 作用 | 层 |
|---|---|---|---|
| **主规范** | | | |
| 1 | [NML 语言规范 v0.5-draft](language-spec/index.md) | 语言的规范性定义：前言、词法、基本概念、类型、声明、表达式、语句、资源（model/formula/algorithm/workflow/function）、资源解析、诊断、版本与兼容。**只规定与目标语言、后端、离散方法无关的 NML 语义。** | 语言层 |
| 2 | [NML EBNF 规范 v0.5-draft](ebnf.md) | **全部产生式的唯一来源**：核心语言的全部产生式。规范正文不再重复列出文法。附录 B 把全部产生式机械汇总到一处，供一次性检索与复制。 | 语言层 |
| **说明性文档** | | | |
| 3 | NML 编程指南 v0.5-draft（筹备中） | 问题驱动的教学文档：每章从物理问题与控制方程出发写弱形式，再落到 NML。示例全部逐字取自真实语料，以 `models/` 的 23 个完整 `model` 为总源头。 | 语言层（说明性） |
| 4 | NML 迁移指南 v0.5-draft（筹备中） | 面向 FEPG 遗留资产的迁移：`.mac` → `model`、`.pde`/`.vde`/`.cde`/`.fde` → 域公式、`.fbc` → 边界公式、`.sch` → `algorithm`、`.gcn` → `workflow`、`geslib`/`gaus.pnt` → `element`/`quadrature`、`pde.lib` → `function`，以及数据侧（`.mdi`/`.io`/`.pre`/`.pos`）与产物（`.ges`/`.nfe`）的处置。 | 跨层 |
| 5 | [NML 标准库参考 v0.5-draft](reference/standard-library.md) | 标准库的资源目录组织、命名规则与查找键；`element` / `quadrature` 只给目录组织与查找键。 | 各层 |
| **元** | | | |
| 6 | [NML 术语与用语规范 v0.5-draft](terminology.md) | **文档集的唯一术语权威**：术语表（中英文对照，按语言层 / 数学基础 / 状态与逻辑域 / 学科用语分列）、全库统一用语对照表、代码标识与旧称反查索引。第 1 章章前给出三层术语体系（数学层 / NML 组织层 / 运行时层）与命名纪律的适用边界（既有名豁免，只约束新增词条）。**不定义语言语义。** | 元 |
| **数据格式** | | | |
| 7 | [NML 前处理数据文件格式 v0.1-draft](reference/preprocess-file-format.md) | 工具中立的材料/参数/边界条件保存与交换格式（`<project>.pre.yaml`）：schema 结构、通用条目语义（描述/量纲/默认值/当前值/num/obsolete/use）、书写风格、生成与合并的格式约定、与 legacy `.pre`/`.mat`/`.cnd` 的映射。**描述语法的语言侧归语言规范 §3.2.1；工具链行为归 nml-cli 架构文档。** | 数据格式层 |

## 2. 各文档章节大纲（v0.5 编排） {#spec-2-各文档章节大纲-v0-5-编排}

### 2.1 《NML语言规范》（主规范） {#spec-2-1-nml-language-spec-v0-5-draft-md-主规范}

```
前言
  读者与角色（按角色推荐的阅读章节）

目录（分七部分：总则 / 词法 / 类型系统 / 声明·作用域·名字解析 / 表达式与语句 / 程序结构与顶层声明 / 领域语义）

第一部分  总则

第 1 章  范围与符合性
    1.1 适用范围
    1.2 文档集定位与分层（指针指向 README）
    1.3 符合性（接受 / 拒绝 / 不重释 / 可追溯）
    1.4 实现限制

第 2 章  术语与记法
    2.1 规范性用语（RFC 2119）
    2.2 术语（资源 / 计算场 / 公式 / 装配 / 逻辑域 / 专用规范等）
    2.3 语法记法（EBNF 摘录与冲突时的取舍）
    2.4 诊断码命名约定（E-<域>-<原因>）

第二部分  词法

第 3 章  源文本与记号
    3.1 源文本与编码
    3.2 注释
    3.3 空白、换行与记号化
    3.4 字面量
    3.5 运算符与定界符

第 4 章  标识符、关键字与别名
    4.1 标识符与限定名
    4.2 关键字与保留字
    4.3 canonical 与四字符缩写
    4.4 退役关键字（v0.5 起为兼容别名）
    4.5 同义与碰撞（material/mate；parameter/para）

第三部分  类型系统

第 5 章  类型
    5.1 基础值类型（int / real / bool / string / cplx）
    5.2 张量类型与形状（ten(rank)）
    5.3 数组类型与维数
    5.4 复数与张量组合
    5.5 显式类型标注 ::type
    5.6 类型推断边界

第四部分  声明、作用域与名字解析

第 6 章  声明与作用域
    6.1 声明与定义
    6.2 作用域与可见性
    6.3 名字绑定与角色
    6.4 可写性

第 7 章  名字解析
    7.1 限定名
    7.2 资源搜索链
    7.3 冲突与遮蔽
    7.4 跨资源解析

第五部分  表达式与语句

第 8 章  表达式
    8.1 字面量、标识符、限定名
    8.2 场引用（#field）
    8.3 张量与复数构造器
    8.4 弱形式与离散引用（[u] / [a;b] / [S]）
    8.5 微分与除法（d(u, x) / u/x / frac(a, b)）
    8.6 调用与索引的分离（圆括号 = 调用；方括号 = 索引）
    8.7 内建标准函数（15 个；`frac` 不在表内，见 §8.5）
    8.8 运算符、优先级与结合性
    8.9 外部过程调用 $name(...)

第 9 章  语句
    9.1 共享 statement 基础
    9.2 位置 × 语句类型允许表
    9.3 资源特定语句（weak_stmt / proj_stmt / precompute_block 等）
    9.4 控制流（if / for / while / repeat / match / with）
    9.5 范围表达式（for i in lo:hi）

第六部分  程序结构与顶层声明

第 10 章 程序结构与执行模型
    10.1 编译单元与顶层结构
    10.2 装配顺序与求值时机
    10.3 状态的生命周期

第 11 章 资源声明
    11.1 资源的通用结构
    11.2 model（计算场、依赖、workflow 嵌套）
    11.3 formula（弱形式、计算场端口、调用与内联）
    11.4 algorithm（lumped、precompute、equation、solution、#state 计算场端口）
    11.5 workflow（start / solve / with / 控制流）
    11.6 function（参数、返回值、effect 推断）

第 12 章 专用规范扩展点
    12.1 扩展机制（三条约束）
    12.2 扩展资源的声明与引用

第七部分  领域语义

第 13 章 数据来源
    13.1 material 与 parameter（与四字符缩写 mate / para）
    13.2 coordinate（与 source = parent | local）
    13.3 sample（当前场的离散采样，含 layer = iterate | previous | committed）
    13.4 runtime（求解器提供的动态量）
    13.5 name::state（算法跨调用状态）

第 14 章 计算场与端口
    14.1 计算场与场引用
    14.2 端口声明：#field(unknown, ...)
    14.3 位置实参与具名实参（键带 #）
    14.4 内联公式：formula(#a(u), #b(v)) ...
    14.5 输入边与状态边（FormulaInputEdge / AlgorithmStateEdge）

第 15 章 逻辑域
    15.1 逻辑域的概念
    15.2 域清单与读写（sys / mesh / mat / bc / result / log / unod / mhs）
    15.3 材料历史通道 mhs（matstate 已退役）

附录 A  弃用与兼容写法对照表（旧写法 → 规范形式）
附录 B  完整 EBNF 入口（指向 [词法与语法（EBNF）](ebnf.md)）
```

兼容与退役节奏见 [README §5.3](index.md)


### 2.2 《词法与语法（EBNF）》（唯一完整文法） {#spec-2-2-nml-ebnf-v0-5-draft-md-唯一完整文法}

```
前言：本文档的定位、与主规范/专用规范的边界

第 1 章  阅读约定
    1.1 EBNF 标记
    1.2 词法层共享

第 2 章  程序结构（program / top_level）

第 3 章  顶层资源（model / formula / algorithm / workflow / function）

第 4 章  model 与计算场（field_block / field_decl / canonical_field_head / legacy_field_head）

第 5 章  formula（formula_decl / formula_item / formula_port_list）

第 6 章  algorithm（algorithm_decl / algorithm_item / domain_attr）

第 7 章  workflow（workflow_decl / workflow_item）

第 8 章  function（function_decl / return_stmt）

第 9 章  语句与控制流（statement / control_stmt / range_expr）

第 10 章 表达式（expr / tensor / complex / 微分糖衣 / call / index_suffix）

第 11 章 类型与字面量（type_spec / literal）

第 12 章 通用记号（arg_list / named_arg / named_value / io_arg_list / ident_list）

第 13 章 I/O 逻辑域（io_stmt / state_target）

第 14 章 词法
    14.1 标识符与限定名
    14.2 字面量正则
    14.3 注释
    14.4 关键字
    14.5 换行

第 15 章 保留扩展槽位

附录 A  本文件与既有规范文档的对应关系
附录 B  完整文法（§2-§14 产生式汇总）
```

> 核心语言范围是 **§3-§14**，§15 是保留扩展槽位。诊断码不在本文件（属语义层）。

### 2.3 `nml-programming-guide-v0.5-draft.md` {#spec-2-3-nml-programming-guide-v0-5-draft-md}

问题驱动：每章从物理问题与控制方程出发，给出弱形式，再落到 NML。示例全部逐字取自真实语料，总源头是 `models/` 的 23 个完整 `model`。

```
前言：本指南的读法（语料来源 + 术语）

第一部分 入门：从物理问题到第一个程序
  第 1 章  有限元程序到底在算什么（强形式 → 弱形式 → 离散系统；资源分工）
  第 2 章  第一个程序：二维稳态热传导（heat.nml 完整走读）
  第 3 章  弱形式三元组 mass / stif / load（[u] 与 [a;b]；vol 是测度因子）
  第 4 章  坐标系与积分测度因子：同一个问题的十一种写法（laplace 全族）

第二部分 核心建模能力
  第 5 章  边界条件（: boundary、stres / hfbc / heatbc、coordinate source = parent）
  第 6 章  时间相关：抛物型方程（heatd.nml、parb / par、bft、集中质量）
  第 7 章  向量场与多未知量：线弹性与应力恢复（del / sel、el.nml、str）
  第 8 章  结构动力学：波动与 Newmark（newmark / wave / waveUr）
  第 9 章  非线性：材料、几何、边界（dam / dfini / dep+sep）
  第 10 章 状态与历史：unod、mhs、::state

第三部分 复杂应用
  第 11 章 不可压缩流动：斯托克斯与 CBS 分裂（stokefem / nscbs、bubble、罚方法）
  第 12 章 对流-扩散与多场耦合（heatcbs / cvcbs、cbsuc 四场）
  第 13 章 电磁场：a-φ 法与复数（afid / afic、|re;im|、curl.xyz）
  第 14 章 热-力耦合家族（hel / hev / hep / hepv / hfini）

第四部分 扩展语言能力
  第 15 章 写自己的单元 element（t3 / q4 / lh2）
  第 16 章 积分规则 quadrature（gauss.g2 / lobatto.q4 / mid.t3）
  第 17 章 函数库 function（pdelib calculus、纯函数 vs 外部过程）
  第 18 章 算法 algorithm（结构、全库一览、lumped 的坑、domain）
  第 19 章 工作流 workflow 与离散局部覆盖（全库一览、超参 elsp.nml）

附录 A  物理方程 → NML 速查
附录 B  常见错误与纠正
附录 C  语料索引：23 个模板对照表
```

### 2.4 `nml-migration-guide-v0.5-draft.md` {#spec-2-4-nml-migration-guide-v0-5-draft-md}

```
前言：本文件面向 FEPG 遗留资产迁移者（不涉及 NML 版本间升级）

第 1 章  迁移目标与流程
    1.1 先把数学和工作流恢复出来，再翻译成 NML
    1.2 FEPG 文件体系：哪些是源，哪些是产物
    1.3 NML 的目标结构
    1.4 迁移流程
    1.5 术语与记法

第 2 章  `.mac` → `model`
    2.1 三段结构
    2.2 第一段：坐标系与单元（`g` 后缀拆成 `quad`）
    2.3 第二段：计算场（耦合场符 → 公式端口实参）
    2.4 第三段：宏命令 → `workflow`
    2.5 完整对照（heat / damfb / cbs / hel）
    2.6 注释、空行与段边界

第 3 章  `.pde` / `.vde` / `.cde` / `.fde` → 域公式
    3.1 四个扩展名的关系，以及以哪一份为源
    3.2 DEFI 段逐行映射
    3.3 `coef` 的四义：端口 / `sample` / `coordinate` / 不迁
    3.4 FUNC 段
    3.5 STIF / MASS / DAMP / LOAD
    3.6 指标记法 `vect` / `matrix` / `_i`
    3.7 复数 `.cde`
    3.8 伪指令与嵌入 Fortran（`@l` / `@w` / `$c6` 等）
    3.9 体积因子与形函数修饰
    3.10 完整对照：del（二维线弹性）
    3.11 `%1 %2 %3`：不进语言层

第 4 章  材料历史：从 `inelm` 到 `mhs` 通道
    4.1 legacy 真正工作的通道是手写的 `inelm`
    4.2 `mhs` 通道定稿
    4.3 提交权不对称必须留在公式文本里

第 5 章  `.fbc` → 边界公式
    5.1 结构与 DEFI 段
    5.2 局部坐标与父单元坐标
    5.3 零刚度投影：后处理场的边界写法
    5.4 对照：面力边界 `stres`

第 6 章  `.sch` → `algorithm`
    6.1 SCH 段结构
    6.2 声明段映射
    6.3 `equation` 段
    6.4 `solution` 段与 `%NOD` / `%DOF`
    6.5 嵌入 Fortran → 控制流与 `::state`
    6.6 `@nbde` → `domain = boundary`
    6.7 算法级 `coef` 的两个职责
    6.8 对照：newmark（时间积分）

第 7 章  `.gcn` → `workflow`
    7.1 GCN 结构
    7.2 语句映射
    7.3 宏命令库展开表
    7.4 `bft` 与时间循环
    7.5 对照：cbs（含子步）

第 8 章  `.sub` / `.gau` / `geslib` → `element` / `quadrature`
    8.1 `geslib *.sub` → `element`
    8.2 `gaus.pnt` → `quadrature`

第 9 章  `pde.lib` 与 `$cc` 子程序 → `function`
    9.1 `pde.lib` 的 `sub` → `function`
    9.2 `$cc` / `$c6` 过程调用 → `$name(...)`
    9.3 退化：直接写进公式体

第 10 章  数据侧与生成物
    10.1 `.mdi`：由 `.mac` 生成，不迁
    10.2 `.io`：元件子程序清单，不迁
    10.3 `.pre` / `.pos`：数据，不是语言
    10.4 `.ges` / `.v30` / `.sub` / `.nfe`：中间产物，禁止作为迁移输入
    10.5 `.npre` 与 I/O 适配器（现状）

第 11 章  改名对照表
    11.1 关键字对照

第 12 章  迁移分组与常见陷阱
    12.1 分组与验收
    12.2 陷阱清单
```

### 2.5 《标准库参考》 {#spec-2-5-nml-standard-library-reference-v0-5-draft-md}

```
第 1 章  资源类型
第 2 章  资源搜索链与查找键
    2.1 搜索链
    2.2 坐标特化
第 3 章  formula 库布局
第 4 章  algorithm 库
第 5 章  workflow 库
第 6 章  function 库
    6.1 函数解析（按坐标后缀）
    6.2 statement 位置的内联前导
```

### 2.6 《术语与用语规范》 {#spec-2-8-nml-terminology-v0-5-draft-md}

前言：文档集的唯一术语权威；只说明词指什么，不定义语言语义

第 1 章  术语表（每条含中文 / 英文 / 标识 / 定义 / 适用范围与区别）
    1.1 语言层：核心语言与资源
    1.2 数学基础
    1.3 状态、逻辑域与生命周期
    1.4 学科与算例用语

第 2 章  用语对照（左列不采用，右列采用）
    2.1 数学用语
    2.2 译名与写法
    2.3 编程用语

第 3 章  代码标识与旧称索引（替代原「待裁定与已知冲突」章；T1-T5 裁定去向见章内说明）

附录 A  中英索引
附录 B  英中索引


## 3. 阅读顺序（v0.5） {#spec-4-阅读顺序-v0-5}

1. 做解析器、语义分析器或 lowerer 时，先读**主规范**与 **EBNF**。
2. 编写 NML 源码时，先读**编程指南**。
3. 做旧资产迁移时，读**迁移指南**。
4. 引用 `q4` / `g2` 等资源时，标准库默认提供。

## 4. 四层判据速查 {#spec-5-四层判据速查}

判一条修订属于哪一层：

| 提问 | 答案指向 |
|---|---|
| "换一个**后端**时它必须保持不变吗？" → 否 | 后端专用规范或构建配置 |
| "换一个**语言语法**时它必须保持不变吗？" → 否 | 不归本规范管 |
| 都不是 → **语言层** | 语言规范 |

### 4.1 专用规范治理 {#spec-5-1-专用规范治理}

新增或修订专用规范时必须遵循：

1. **EBNF 登记**：写出完整的产生式，附加到 [EBNF §15](ebnf.md) 的保留扩展槽位。
2. **规范文档**：在该专用规范的文档中给出语义约束、诊断码与示例。
3. **支持矩阵**：在专用规范文档的能力表中标注该专用规范是否被覆盖；未覆盖的专用规范调用必须报错，诊断码由对应后端专用规范定义。

### 4.2 分层硬约束 {#spec-5-2-分层硬约束}

| 层 | 不得规定什么 |
|---|---|
| 语言层 | 任何目标语言构造（如 `common` / `pointer` / `block data` / Fortran 寻址公式 / 变量命名 / 文件名 / 子程序名） |
| 后端专用规范 | 影响数值解的内容（如资源取值规则、材料状态形状） |

### 4.3 兼容与退役节奏 {#spec-5-3-兼容与退役节奏}

NML 1.0 之前的兼容策略按以下三层叠加（这是**文档集层面**的索引——具体规则散在各章）：

| 层 | 规则出处 | 当前状态 |
|---|---|---|
| **关键字别名层** | [语言规范 §4.3](language-spec/lexical.md) | 全称与四字符缩写长期并存；[§4.4](language-spec/lexical.md) 的 `disp`、`integ` 保留为同义别名 |
| **符号差异容忍层** | [语言规范 §14.2](language-spec/domain.md) | v0.4.x 不带 `#` 的端口写法**不**保留——`#` 是 v0.5 起的硬约束 |
| **重大变更退役层** | [语言规范 §8.6](language-spec/expressions.md) / [§15.3](language-spec/domain.md) / [§4.4](language-spec/lexical.md) | 圆括号索引写法、`matstate` 关键字等不设迁移期，加载即识别为非法写法 |

manifest 必须记录实际生效的兼容层与所用的别名 / 退役兼容代码。已采用的兼容代码在 1.0 后应转为硬错误。


## 5. 版本策略（不变） {#spec-6-版本策略-不变}

NML 源文件在 1.0 前不要求写版本头。工具链通过 manifest 记录实际使用的解析器专用规范、规范基线、编译器版本、资源路径和资源 hash。

## 6. 编写原则 {#spec-7-编写原则}

- **规范正文**只定义与目标无关的 NML 语义；具体的后端桥接、遗留文件格式和当前实现限制，统一放到专用规范或实现说明中。
- **所有示例**统一从 FEPG 语料仓库抽取（相对本目录：`../../../fepg/fepg/`，即 `mfel/fepg/fepg`；检出位置不同时以环境变量 `FEPG_ROOT` 覆盖）。其中 `models/` 是完整 `model` 的总源头，`formula/` / `element/` / `quadrature/` / `algorithm/` / `workflow/` / `function/` 是资源库；`mflib/` 与 `.fde` / `.fbc` / `.ges` 只是**迁移来源**，不是示例来源，其内容只在迁移指南中作为反面教材出现。
- **中文术语**：规范正文统一使用"弱形式 / 形函数 / 节点自由度 / 张量 / 复数 / 端口 / 引用 / 计算场"，不混用"弱式 / 形状函数 / 自由度 / 矢量"等同义近义词。**「字段」只用于数据记录项义（如 `manifest 字段`），不用于指计算场**；唯有引用 FEPG legacy 文本时用 legacy 原文术语并在脚注注明规范用语。
