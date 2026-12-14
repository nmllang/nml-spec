---
id: v0.5-implementation-profile
title: 实现契约与后端规范
status: draft
nml_version: '0.5'
updated: '2026-09-17'
canonical: /v0.5/implementation-profile/
translation: false
---

# NML 实现契约与后端规范 v0.5-draft

状态：草案
基线：NML v0.5-draft
更新时间：2026-09-17

本文件是 NML 工具链的**实现与后端层**规范，分两部分：

| 部分 | 章 | 内容 | 换后端时 |
|---|---|---|---|
| 第一部分 实现契约 | 第 1–7 章 | 诊断契约、诊断码注册表、接受准则、缺失资源硬错误、manifest 规范 | **必须保持不变** |
| 第二部分 FEPG 后端专用规范（`fepg-fortran`） | 第 8–23 章 | 复数下译、状态物理布局、命名约定、外部过程、legacy 产物处置 | 可以完全不同 |

分界判据沿用 [语言规范 §1.2](language-spec.md) 的三层分工：

- **第一部分**规定的全部内容都不依赖某个后端，也都不是 NML 源语言的语义。
- **第二部分**规定的全部内容都不影响数值解，只对 `fepg-fortran` 后端生效。另一个后端应当另立自己的专用规范，不修改本部分。

> **合并说明**：v0.5-draft 早期这两部分是两份独立文件（`nml-implementation-profile` 与 `nml-fepg-backend-profile`）。因当前只有一个后端、且两部分引用高度交织，现合为本文件并连续编号。**第一部分原有章号（§1–§7）未变**，既有跨文档锚点继续有效；第二部分原 §1–§15 顺延为 §8–§23。

## 目录 {#spec-目录}

**第一部分 实现契约（跨后端，换后端时须保持不变）**

- 前言：v0.4.2 → v0.5 的变化
- 第 1 章 诊断契约
- 第 2 章 诊断码注册表（v0.5 沿用名单）
- 第 3 章 接受准则
- 第 4 章 缺失资源硬错误
- 第 5 章 manifest 规范
- 第 6 章 与语言 / 后端两层的关系
- 第 7 章 非目标

**第二部分 FEPG 后端专用规范（`fepg-fortran`）**

- 第二部分前言：v0.5 与 v0.4.2 的差异速览
- 第 8 章 专用规范身份
- 第 9 章 构建配置接口
- 第 10 章 复数下译（`complex_lowering`）
- 第 11 章 状态物理布局（`state_storage`）
- 第 12 章 algorithm 构建标记（临时）
- 第 13 章 `[legacy.fepg-bridge]`（仅历史对照用）
- 第 14 章 旧实现迁移记录：桥接流水线
- 第 15 章 当前支持的核心能力（v0.5 增补）
- 第 16 章 `.mdi` 旧实现迁移记录
- 第 17 章 `.ges` 旧实现迁移记录
- 第 18 章 `.v30` 与 `.sub` 旧实现迁移记录
- 第 19 章 文件与子程序命名约定
- 第 20 章 `unod` 与 `mhs` 运行时
- 第 21 章 外部过程
- 第 22 章 缺失资源硬错误
- 第 23 章 非目标

**附录**

- 附录 A 与规范正文的引用约定

---

# 第一部分 实现契约

## 前言：v0.4.2 → v0.5 的变化 {#spec-前言-v0-4-2-v0-5-的变化}

v0.4.2 时期没有独立"实现契约"文档；诊断码表、接受准则与缺失资源硬错误表分散在主规范 §15 §16 与 FEPG 后端专用规范 §14。本次重构把它们集中到第一部分：

| 内容 | v0.4.2 原位置 | v0.5 现位置 |
|---|---|---|
| 严重级别（`E-*` / `W-*` 模型） | 语言规范 §15.1 | 第一部分 §1.1 |
| 诊断码总表（语言层） | 语言规范 §15.2.1 | 第一部分 §2 |
| 已退役诊断码 | 语言规范 §15.2.3 | 第一部分 §2.5 |
| 接受准则 | 语言规范 §16.1 | 第一部分 §3 |
| 缺失资源硬错误 | FEPG 后端专用规范 §14 | 第一部分 §4 |
| 关键字别名层 / 退役层 / manifest 约定 | 语言规范 §16.2（兼容策略） | README §5.3（文档集层面索引）+ 第一部分 §5.2 |

**这一拆分带来的语义变化**：

1. **规范不再固定具体诊断码名**——码名视为工具链实现的可换 ID，规范只规定"什么算违规"和"是否硬错误"。但 v0.5 的实现沿用一张名称表，第一部分 §2 把当前沿用的码名一起记入，对实现者仍可作引用。

2. **后端专用规范不再背负"任何 nml 命令都不许回退 legacy"这条总约束**——它属于任何后端都要遵守的契约。后端专用规范只保留 FEPG 专属说明（`mac/FEPG` 工具链自身仍可独立运行 legacy 流程，这不属于 NML 编译链）。

3. **违规类别与诊断码从主规范外移到第一部分**——语言规范只定义"什么是合法 NML 程序"。哪些写法是违规、按什么级别处置（`E-*` / `W-*`），由第一部分 §1 / §2 给出。

---

## 第 1 章 诊断契约 {#spec-第-1-章-诊断契约}

### 1.1 严重级别 {#spec-1-1-严重级别}

诊断分两类：

| 严重级别 | 行为 |
|---|---|
| `E-*` | 错误。`nml` 子命令（`build` / `check` / `fmt` 等）在该调用点上**必须中止**当前编译单元，并按 [§4](#) 的方式发布诊断。 |
| `W-*` | 警告。`nml` 子命令可以继续，但 manifest 必须**记录**该警告（含触发点 span 与诊断码），以便后续治理。 |

manifest 的诊断字段在 v0.5 由 §5 规定。

### 1.2 规范只规定"违规类别"，不规定具体码名 {#spec-1-2-规范只规定-违规类别-不规定具体码名}

**触发条件 + 是否硬错误**属于规范约束，由 [语言规范 §2.4](language-spec.md) 给出。

**具体诊断码名**属于实现约定，第一部分 §2 的码名表给出当前 v0.5 实现沿用的命名供实现者参考。实现者**可以**采用其它码名（如 `E1011`、驼峰式码名、合并到 `E-SYNTAX-INVALID` 之类），只要：

- 每条违规都唯一对应一个码名（不允许"被并到 `E-SYNTAX-INVALID` 后语义消失"）。
- 触发条件集合不被遗漏（即第一部分 §2 的每行都必须至少对应实现里的一个码）。
- 退役/弃用警告在 manifest 字段里有可机读记录。

### 1.3 命名规约（沿用的码名） {#spec-1-3-命名规约-沿用的码名}

v0.5 沿用的诊断码形如：

```text
<E|W>-<主域>-<子项>
```

| 段 | 含义 | 实例 |
|---|---|---|
| 前缀 | `E` 错误 / `W` 警告 | `E` |
| 主域 | `FORMULA` `FUNCTION` `TENSOR` 等 | `FORMULA` |
| 子项 | 名称化的违规现象 | `PORT` `IO` `SCHEDULING` |

实现者可在主域、子项两层自由组合，但**同一触发条件**在不同主域不应给不同码名（否则会跨域失配）。

### 1.4 诊断的发布位置 {#spec-1-4-诊断的发布位置}

诊断发布位置按 [EBNF §9](ebnf.md) 与语言规范给出的 span 模型：

- 词法 / 解析类诊断：对齐到出错 token。
- 语义类诊断：跨多 token 时取 `from`= 第一个相关 token、`to` = 最后一个相关 token；同一违规被多次触发时按调用点 span 去重。

---

## 第 2 章 诊断码注册表（v0.5 沿用名单） {#spec-第-2-章-诊断码注册表-v0-5-沿用名单}

本节是当前 v0.5 实现沿用的诊断码表（按 §1.2 可换实现），供实现者参考的语义真源是 [语言规范](language-spec.md) 各章。

### 2.1 语言层 {#spec-2-1-语言层}

| 代码 | 触发条件 | 规范原文 |
|---|---|---|
| `E-AMBIG-RESOURCE` | 资源注册表同优先级重复 | 标准库参考 §2.1 |
| `E-DUPLICATE-FIELD-DEPENDENCY` | 同一计算场同时使用旧式 `<-` 和公式输入绑定 | §8 |
| `E-FORMULA-PORT` | 公式端口声明或调用绑定与规范不一致（端口名 / 具名键缺 `#`、键值不匹配、键值未带 `#`） | §10 |
| `W-EMPTY-ARGS` | 使用了可省略的空参数列表 `()` | §6 |
| `E-UNKNOWN-ATTR` | 疑似拼错的已知属性 | §3 |
| `W-LEGACY-HYPHEN` | 裸写的带连字符遗留资源名 | §2 |
| `W-LEGACY-CALLFORM` | model 属性写成了调用式 | §8 |
| `W-DEAD-LOCAL` | 赋值后的局部值从未读取 | §7 |
| `E-FORMULA-IO` | 公式中直接出现 `read/write/log`（不适用于 `read/write(mhs, ...)`） | §8.2 |
| `E-BOUNDARY-DISP` | 边界 `unknown` 无法唯一推断 | §8.2 |
| `E-FORMULA-SCHEDULING` | 公式体内出现 `start/solve/workflow` 调度语句 | §8.2 |
| `E-ALGO-SCHED` | algorithm 调用 workflow 调度原语 | §8.3 |
| `E-DEP-MISMATCH` | workflow 的依赖参数与场声明不一致 | §8.4 |
| `E-DEP-ORDER` | 依赖场在所有路径上都未先行求解 | §8.4 |
| `E-READONLY-BUILTIN` | 给只读运行时状态赋值 | §5 |
| `E-TENSOR-SHAPE` | 张量运算的形状不相容 | §4 |
| `E-READONLY-ASSIGN` | 只读角色的名字出现在赋值左侧 | §5 |
| `E-ASSIGN-SHAPE` | 赋值两侧的形状或元素类型不一致 | §4 |
| `E-FUNCTION-RETURN-SHAPE` | 同一 function 的多个 `return` 形状 / 类型不一致 | §8.5 |
| `E-STATEMENT-NOT-ALLOWED` | 当前资源不允许该语句类型 | §7 |
| `E-RANGE-NOT-INTEGER` | `for i in lo:hi` 的某个端点不是整数 | §7 |
| `W-FOR-ITER-NOT-RANGE` | `for i in <expr>` 的迭代对象不是 range | §7 |
| `E-MATE-PARA-SHADOW` | `material` / `parameter` 在同一公式中重名 | §9 |
| `E-CHAIN-DERIV` | 链式导数糖衣，例如 `u/x/y` | §6.5 |
| `E-INDEX-PAREN-RETIRED` | 圆括号索引写法在 v0.5 退役 | §6.6 |
| `E-NML-SEMANTIC-BUILTIN-RESERVED` | pdelib 函数库定义了一个内建名 | §6.7 |
| `E-NML-SEMANTIC-BUILTIN-SIGNATURE` | 内建函数实参个数不匹配 | §6.7 |
| `E-NML-WEAK-FORM-NOT-DECOMPOSED` | 弱形式系数通道上的内建表达式 operand | §6.7 |
| `E-MATSTATE-REMOVED` | 写出已退役的 `matstate(...)`；v0.5 起改用 `array(...)` + `read/write(mhs, ...)` | §13.2 |
| `W-LEGACY-DOT` | 弃用的 `dot(a, b)` 写法 | §6.4 |
| `E-FUNCTION-NOT-FOUND` | function 注册表未命中 | §8.5 |
| `E-AMBIG-FUNCTION` | function 候选歧义 | §8.5 |
| `E-FUNCTION-COOR-MISMATCH` | 显式 function 坐标后缀与上下文不兼容 | §8.5 |
| `E-FUNCTION-RETURN-MISMATCH` | 调用返回形状与上下文不匹配 | §8.5 |
| `E-FUNCTION-EFFECT-UNSUPPORTED` | 调用点不允许该 function 的推断 effect | §8.5 |
| `W-FUNCTION-SHADOW` | 高优先级 function 覆盖了低优先级 function | §8.5 |
| `E-PRECOMPUTE-EFFECT` | `precompute` 块内出现副作用（`read`/`write`/`log` / 外部过程 / 节点坐标下标写） | §8.3 |

### 2.2 后端专用规范的诊断码 {#spec-2-2-后端专用规范的诊断码}

后端专用规范在遇到本层专属情况时可以有自己的码名（如 `E-FEPG-FORTRAN-COMMON-CONFLICT`），但必须**不**与语言层的码名重复；码名清单见第二部分 §22。

### 2.3 跨层码名作用域 {#spec-2-3-跨层码名作用域}

- **语言层码名**：在解析期或语义期抛出，受当前选用的解析器专用规范（即语言规范 §1.3 的"符合性"）影响。
- **后端专用规范码名**：在下译期或产物生成期抛出，受该后端专用规范的合法配置键约束。

跨层码名命名约定见 §1.3；同一触发条件跨层不应有多个码名。

### 2.4 诊断的去重 {#spec-2-4-诊断的去重}

同一调用点上同一码的多次触发，**只报一次**：取 `from`= 第一次出现、`to` = 最后一次出现的 span 范围。语义层已保证"同一资源同一性质只触发一次"，此规则只在解析层（同一 token 重复触发）下生效。

### 2.5 已退役的诊断码 {#spec-2-5-已退役的诊断码}

| 代码 | 退役原因 |
|---|---|
| `W-AMBIG-DERIV` | 曲线坐标中微分 / 除法歧义已通过判据收紧（只看角色）消除，详见 [语言规范 §8.5](language-spec.md) |
| `E-CALL-INDEX-AMBIG` | 圆括号索引写法在 v0.5 退役后，圆括号后缀只有"调用"一种含义，无需消歧 |
| `E-EXTERNAL-UNDECLARED` / `E-EXTERNAL-ARG-TYPE` / `E-EXTERNAL-EFFECT-FORMULA` | `$name(...)` 取消注册表与 effect 校验（v0.4.2）；详见 [语言规范 §8.9](language-spec.md) |
| `E-MATSTATE-SHADOWED` | `matstate` 已退役（v0.5），见 [变更记录 §6](changes/change-log.md) |
| `E-MATSTATE-SCOPE` | `matstate` 已退役（v0.5），见 [变更记录 §6](changes/change-log.md) |
| `W-MATSTATE-SCOPE-DEPDEP` | `matstate` 在 v0.5 **整体退役**，`matstate(..., scope = ...)` 无处可写，该码不再产生；改用 `E-MATSTATE-REMOVED` |

实现者在历史日志中可能仍会读到上述码名；按"不再产生"的语义忽略即可，不应误以为是新硬错误。

---

## 第 3 章 接受准则 {#spec-第-3-章-接受准则}

### 3.1 真源：IR 层 {#spec-3-1-真源-ir-层}

v0.5 引入的语法**必须由从 IR 直接下译**的正式链实现，不得把"生成的 `.ges` / `.glt` 能通过 legacy 工具链"当作接受准则：

```text
NML AST -> NML IR -> FortranElementBackend -> .f90
```

这条链路**不**经过 `.ges`、`.mdi`、`.v30`、`.sub`、legacy parser，也不读取 `[legacy.fepg-bridge]` 配置；详见第二部分 §14。

### 3.2 legacy 字节比对的角色 {#spec-3-2-legacy-字节比对的角色}

- legacy 产物的字节比对只能作为**迁移期的辅助证据**，用于定位差异，不能作为新语法的通过判据。
- legacy 侧本身可能是坏 oracle：`ges/ges.lib` 的 `d1lh2.sub` 的 `st2` 与 `st1` 代数恒等，照它比对只会把缺陷固化。

### 3.3 通过 ≠ 正确 {#spec-3-3-通过-正确}

以下任何一项**都不**等于语义正确：

| 形态 | 为什么不能当接受准则 |
|---|---|
| `.ges` 生成成功 | 字节过得了 legacy 编译器不代表 IR 正确 |
| Fortran `-fsyntax-only` 通过 | 语法合法不代表语义正确 |
| 程序能编译链接 | 同上，且运行时才能在边界条件下暴露错误 |

### 3.4 v0.5 新增语法的接受准则 {#spec-3-4-v0-5-新增语法的接受准则}

新语法的接受准则应落在：

1. **IR 层断言**：IR 上可判定的不变量，例如形状相容、端口绑定与依赖次序。
2. **数值 oracle**：解析解（针对含已知闭式解的问题）或独立推导值（用另一份实现或手算结果）。

具体测式设计、测试组织与门禁配置属于实现者自由度；本文不规定。

### 3.5 对已有 legacy 公式的迁移 {#spec-3-5-对已有-legacy-公式的迁移}

对已有 legacy 公式的迁移，**字节一致仍是有用的回归信号**——但它证明的是"迁移没有改变行为"，不是"新语法实现正确"。这两个命题不能互相替代。

### 3.6 接受准则的发布 {#spec-3-6-接受准则的发布}

`nml` CLI 在每次构建结束时输出 `nml build --report=acceptance`：列出本次构建已通过的 IR 断言与数值 oracle（在 `nml.toml` 或 `--strict` 标志给出时强制要求新功能均在列）。该字段写入 manifest。

---

## 第 4 章 缺失资源硬错误 {#spec-第-4-章-缺失资源硬错误}

### 4.1 总约束 {#spec-4-1-总约束}

NML 编译链**不允许**任何公式的 legacy fallback。`nml` 命令遇到缺失资源必须以**硬错误**中止生成，**不得**回退到 `mflib`、`.sch`、`maclib`、`pde.lib` 或任何其他旧产物。

| 缺失的 NML 资源 | 行为 | 当前沿用诊断码 |
|---|---|---|
| `formula` | 硬错误并中止 | `E-FORMULA-NOT-REGISTERED`（沿用实现 `E0454`） |
| `algorithm` | 硬错误并中止 | `E-ALGORITHM-NOT-FOUND` |
| `workflow` | 硬错误并中止 | `E-WORKFLOW-NOT-FOUND` |
| `function` | 硬错误并中止 | `E-FUNCTION-NOT-FOUND`（与 §2.1 同名，跨层但语义一致） |

诊断消息模板：明确说明 **"`nml` 命令不会回退到 legacy `.fde`/`.fbc`/`.sch`/`maclib`/`pde.lib`，请把资源补到 NML 资源目录下"**。

### 4.2 静默回退的危险 {#spec-4-2-静默回退的危险}

静默回退是"能跑、数值错"的典型来源：一份未识别的 formula 默认走 `.fde`，产出的 `.mdi` 与 `ELEMENT-RELATED` 段对不上场间绑定，运行时只在边界条件下露馅。报错比静默跑错更便宜，因此 §4.1 的硬错误是该风险的最低成本防线。

### 4.3 与 FEPG 工具链的关系 {#spec-4-3-与-fepg-工具链的关系}

`mac/FEPG` 工具链自身仍可独立运行 legacy 流程——这是**另一条**路径，与 NML 编译链相互独立、不可互相回退。旧 `mflib` 资源的导入由独立迁移工具提供，不在 `nml` 命令链路上；详见 迁移指南 §1.2（筹备中）。

### 4.4 资源搜索链 {#spec-4-4-资源搜索链}

`nml` 解析期按 [标准库参考 §2](reference/standard-library.md) 给出的搜索链查找资源。**任何**未命中都按 §4.1 处理，不允许在搜索链之外"找到 fallback"。

### 4.5 实现者在交付前应当自检 {#spec-4-5-实现者在交付前应当自检}

- 是否在解析期就发布了 `[legacy]` 警告？如果是，回到 §1.1 把警告升级为硬错误。
- 是否在资源哈希未匹配时被绕过？如果是，把 hash 校验改为强制。
- 是否在产物生成前后允许"如果未编译就走 legacy 桥"？如果是，禁止该后路径。

---

## 第 5 章 manifest 规范 {#spec-第-5-章-manifest-规范}

### 5.1 定位：manifest 是构建输出，不是配置 {#spec-5-1-定位-manifest-是构建输出-不是配置}

manifest 是**一次构建结束后产出的证据记录**，回答"这次下译用了什么、走了哪些兼容路径、产物能否复现"。它不是配置文件：

| | 配置 | manifest |
|---|---|---|
| 方向 | 输入 | 输出 |
| 由谁写 | 用户（构建配置文件 / 命令行） | `nml` 命令 |
| 例子 | `[backend.fepg-fortran]` 的 `complex_lowering` 取 `split`（见第二部分 §9） | 记录本次**实际生效**的配置为 `split` |
| 可否手改 | 用户可编辑 | 只读；改动即失效 |

正因为它是输出证据，[语言规范 §1.3](language-spec.md) 才能把符合性的第 4 条"可追溯"建立在它之上。

### 5.2 实现状态：本版不规定格式、文件名与字段名 {#spec-5-2-实现状态-本版不规定格式-文件名与字段名}

**nml-cli 当前没有 manifest 写出器。** 已实现的是 manifest 的**数据来源**，未实现的是**序列化与写出**：

| 已实现（数据来源） | 提供什么 | 位置 |
|---|---|---|
| `FormulaRegistry::iter_entries()` | 全部已注册公式条目 | `src/core/nml/ir.rs` |
| `FormulaRegistry::invalid_records()` | 全部失败记录 | 同上 |
| `FunctionRegistry::iter_entries()` | 全部 function 条目 | 同上 |
| `GenerationPlan::iter()` | 全部覆盖决策 | `src/core/nml/lower/generation_plan.rs` |
| `Diagnostics` | `E-*` / `W-*` 记录（含 span 与码名） | 多处 |

上述 API 的文档注释均写明"供 manifest"的用途，说明 manifest 是既定设计方向，而非事后设想。

因此本版**只规定必须记录的信息类别**（§5.3），**不规定**序列化格式、文件名、schema 版本号与具体字段名。在没有任何实现可参照的情况下把这些写死，等于凭空捏造；它们应在写出器落地时由实现确定，并**回写本文件**。

**由此产生的符合性差距**：语言规范 §1.3 第 4 条要求"可追溯"，而当前实现尚无 manifest 产出，故**当前实现尚不完全符合该条**。这是规范与实现之间的已知差距，照实记录，不通过放宽规范来掩盖。

### 5.3 必须记录的信息类别 {#spec-5-3-必须记录的信息类别}

一次构建产出一份 manifest，其内容至少须可回答以下问题：

| # | 信息类别 | 为什么必须 |
|---|---|---|
| 1 | **规范基线**：NML 语言规范版本、各层专用规范版本、解析器专用规范 | 判定"按哪一套规则下的译" |
| 2 | **工具链版本** | 同版本规范配不同工具链仍可能产出不同代码 |
| 3 | **资源清单**：每个被读取资源的路径 + 内容 hash | 可复现的最小充分条件 |
| 4 | **资源解析结果**：命中的资源、其查找键（坐标）、被覆盖的低优先级资源 | 覆盖关系必须可追溯（语言规范 §7） |
| 5 | **后端配置**：最终生效的配置 | 同一份 NML 在不同配置下产出不同代码，不记录则无从区分 |
| 6 | **诊断**：全部 `E-*` 与 `W-*`，每条含严重级别、码名、span、消息 | `W-*` 允许继续但必须留痕（§1.1） |
| 7 | **兼容层**：实际采用的别名与遭遇的退役码 | 这些在 1.0 后转为硬错误，须先知道谁还在用 |

第 4 项的"被覆盖的低优先级资源"是覆盖可追溯的落点：高优先级覆盖低优先级是**允许**的，但不得只覆盖不留痕。

### 5.4 兼容层记录 {#spec-5-4-兼容层记录}

[README §5.3](index.md)（文档集层面的兼容与退役节奏索引）要求记录：

- 本次构建实际采用的别名（如 `disp` 被改写为 `unknown`）；
- 本次构建实际遭遇的退役码（如圆括号索引已全部报错）。

### 5.5 接受准则发布 {#spec-5-5-接受准则发布}

按 §3.6 输出接受准则报告时，除常规诊断外还须记录 IR 断言与数值 oracle 的结果，形如：

```text
ir_assertions    = ["shape-compat:selheat", "dep-order:str"]
numerical_oracle = ["selheat:static:1e-9", "heatxy:transient:1e-8"]
```

具体承载形式（manifest 内段落 / 独立报告文件）由实现确定。实现者自由的测试设计在此约束下展开。

### 5.6 各层义务索引 {#spec-5-6-各层义务索引}

| 来源 | 往 manifest 写什么 | 出处 |
|---|---|---|
| 语言层 | 专用规范扩展、别名与兼容层的使用须可追溯 | 语言规范 §1.3 |
| 语言层 | 名字解析的覆盖关系 | 语言规范 §7 |
| 标准库 | 资源目录组织与查找键是资源清单的来源 | 标准库参考 §2 |
| 后端 | 最终生效的后端配置 | 第二部分 §9 |
| 后端 | 每个 formula 的 NML 来源路径 | 第二部分 §16 |
| 后端 | **外部过程 `requires_external` 不记录**（NML 不替后端维护链接白名单） | 第二部分 §21 |
| 工具链 | `E-*` 与 `W-*` 全部记录（含 span 与码名） | 第一部分 §1.1 |

## 第 6 章 与语言 / 后端两层的关系 {#spec-第-6-章-与语言-后端两层的关系}

| 层 | 文档 | 范围 | 与第一部分的关系 |
|---|---|---|---|
| 语言层 | [NML语言规范](language-spec.md) | 语义、词法、类型、资源 | 规定"什么算违规"，引用第一部分 §2 的具体码名 |
| 实现契约 | **第一部分** | 跨后端的工具链契约 | — |
| 后端专用规范 | **本文件第二部分**（`fepg-fortran`） | FEPG 专属下译约定 | 自己的诊断码名（§2.2）单独维护；§4 的"硬错误"在此被引用 |

实现契约层是**唯一**在跨后端视角下成立的层。语言层与后端专用规范都可以与具体语法 / 具体后端"绑死"，唯独本层不允许——它必须能被任意实现跨过去都能继续成立。

---

## 第 7 章 非目标 {#spec-第-7-章-非目标}

第一部分不标准化以下内容：

1. **具体诊断码名的唯一形式**——见 §1.2。
2. **任何后端专属的下译约定**——见第二部分 §8。
3. **工具链实现细节**（如错误信息的高亮颜色、`--strict` / `--report=acceptance` 的命令行语法）——这些留给 `nml` 命令自身。

---

# 第二部分 FEPG 后端专用规范（`fepg-fortran`）

本部分定义当前 FEPG 兼容 Fortran 后端如何解释 NML IR。它不是核心语言规范。

按 [NML 语言规范 §1.2](language-spec.md) 的三层分工，本部分位于**后端专用规范**层。判据：这里规定的**全部内容都不影响数值解**——换后端时这一层可以完全不同。

## 第二部分前言：v0.5 与 v0.4.2 的差异速览 {#spec-第二部分前言-v0-5-与-v0-4-2-的差异速览}

v0.5 后端专用规范与 v0.4.2 一致的主要章节保持不变；以下章节有更新：

| 章节 | 状态 | 摘要 |
|---|---|---|
| §11 `state_storage` | 扩展 | 增补 `mhs` 通道的运行时约定 |
| §15 当前支持的核心能力 | 更新 | 增补 `mhs` / `sample` 层 |
| §20 `unod` 运行时 | 扩展 | 增补 `mhs` 运行时 |

其余章节与 v0.4.2 一致并入本部分。

---

## 第 8 章 专用规范身份 {#spec-第-8-章-专用规范身份}

专用规范名：

```text
fepg-fortran
```

目标：

```text
与当前 FEPG runtime 和 nml-cli 生成的项目结构兼容的 Fortran 90 源码。
```

## 第 9 章 构建配置接口 {#spec-第-9-章-构建配置接口}

构建配置（在 `nml.toml` 或命令行给出）在本部分给出的合法取值中选一个。manifest 必须记录最终生效的配置。

```toml
[backend.fepg-fortran]
complex_lowering      = "split"   # FEPG 兼容模式只支持 split
state_storage         = "runtime_managed"  # 后端运行时的持久状态服务
```

未显式给出时，本部分的**默认值**是：

| 键 | 默认值 |
|---|---|
| `complex_lowering` | `split` |
| `state_storage` | `runtime_managed` |

**`algorithm_marker_boundary` 不在正式配置接口中。**。它只服务 legacy `.gcn` / `.ges` 文本生成阶段，对 NML IR 与数值解均无影响 —— 不属于 `[backend.fepg-fortran]` 的合法配置键。仍需要打开该标记的旧式 `.gcn` 工作流，请使用 `[legacy.fepg-bridge]` 配置段（§13）。直连 IR 的 Fortran 后端落地后，该段与该标记一起删除。

## 第 10 章 复数下译（`complex_lowering`） {#spec-第-10-章-复数下译-complex_lowering}

NML 语言层只表达复数数学对象（`cplx` 类型、`|re; im|` 构造、复数算术）。把一个复数方程下译为实数线性系统，**是**下译策略，不是模型语义。

### 10.1 `split`（本部分唯一合法值） {#spec-10-1-split-本部分唯一合法值}

一个复数未知量 `u` 拆成两个实未知量 `ur`、`ui`（变量命名约定见 §10.2），`cplx` 值 `|ar; ai|` 出现在表达式里就按 `a_r + i*a_i` 展开。一个 2 维复数方程组对应 4 维实数线性系统（2×2 块结构）。这是当前 FEPG 兼容输出格式要求的形态。

`fepg-fortran` 专用规范**只支持** `split`。

### 10.2 命名约定 {#spec-10-2-命名约定}

`split` 模式下，**实/虚分量变量命名由本部分规定**。约定：`u` 拆为 `ur`（实部）与 `ui`（虚部）。`ax` 拆为 `axr`、`axi`，依此类推。该约定可被构建配置覆盖，但**不**应在源码层表达。

## 第 11 章 状态物理布局（`state_storage`） {#spec-第-11-章-状态物理布局-state_storage}

语言规范 §13.5 / §15.3 把 `name::state` / `mhs` 定义为**通道声明**，并明确"公式不感知物理存储"。本节规定后端运行时如何把这两条声明落地为实际的Fortran 存储。

`state_storage` 选择的是一项**后端运行时服务**，而不是一种"每次调用怎么分配数组"的工程细节。无论选哪个值，运行时都必须保证：状态在时间步之间持久、进入某材料点时被装入、离开时被写回、不因公式子程序被反复调用而重新分配。该键不面向普通工程用户，属于后端维护者的配置面。

### 11.1 `runtime_managed`（默认，当前唯一实现） {#spec-11-1-runtime_managed-默认-当前唯一实现}

运行时持有材料状态的所有权。在 `fepg-fortran` 专用规范下，它以按单元名命名的共享 `common` 段实现：公式子程序（`beq4.f90`、`ceq4.f90`）发出**完全相同**的段名、存储名和成员顺序，状态才真正连通：

```fortran
      logical sq4_init
      real*8, pointer :: inelmq4(:)
      common /sq4/ inelmq4,sq4_init
```

状态点的物理身份由运行时确定：进入当前单元（`num`）的当前积分点（`igaus`）时，运行时把 `inelm<el` 指向该点的；公式内的 `str` 读到的是**当前材料点的工作向量**（局部一维数组），与持久存储是分开的两段。

### 11.2 寻位公式 {#spec-11-2-寻位公式}

材料状态是每积分点一份，因此偏移是：

```text
(num - 1) * ngaus * ncomp + (igaus - 1) * ncomp
```

拷入拷出发生在积分点循环**体内**：进入该积分点时按上式定位并拷入 `str`，本构计算完成后按同一偏移拷回。

### 11.3 `mhs` 通道的运行时载体（v0.5 增补） {#spec-11-3-mhs-通道的运行时载体-v0-5-增补}

`mhs` 与 `unod` 同款语义（**不是外部 I/O**）。当前 Fortran 直出实现只发射**分配**（`allocate` + 清零 + `s<基>_init` 门），**不发射 `deallocate`**——存储生命周期由进程承担，与桥时代 oracle（`mac-samples` 的 matstate 通道）一致。

`mhs` 的存储**按核名基分立**（每核独立 `inelm<基>` / `/s<基>/` / block data `bdmhs<基>`）。当前实现按核分立存储，跨公式共享未被行使（现语料每单元至多一个 mhs 公式）。"同单元同宽共享"留待核名基命名改造时收编（届时须连同跨公式宽度一致性检查一起收紧）。

### 11.4 实现约束记录 {#spec-11-4-实现约束记录}

- `allocatable, save` 是**子程序级** static，不是跨子程序共享 —— 两个子程序各自声明同名 `allocatable, save` 会得到两份独立存储。
- `common` 与 `allocatable` **属性冲突**（标准 Fortran 要求 COMMON 有固定存储，gfortran 报 `COMMON attribute conflicts with ALLOCATABLE attribute`）。`pointer` 没有这个限制，且仍支持运行期 `allocate`。

### 11.5 不接受的存储形态 {#spec-11-5-不接受的存储形态}

**不提供"每次调用自行分配"的存储选项。**。早期草案曾列出一个 `per_call_allocatable` 值，让每个公式子程序内部用 `allocatable, save` 按 `num` / `igaus` 维度自管状态。该名称和语义都不成立：材料状态既不能随公式调用被重新分配，也不能失去跨时间步的持久性。

## 第 12 章 algorithm 构建标记（临时） {#spec-第-12-章-algorithm-构建标记-临时}

本节是**历史桥接记录**，不属于 `fepg-fortran` 正式配置接口。`boundary` 标记是 `.gcn` 文本阶段的产物，**不影响 NML IR**，关掉也不改变任何数值结果。

> ⚠ **v0.5 起正式 NML 链不接受 `boundary = true`**。算法层边界语义只由 `domain = boundary` 表达。仍需要它来对照 legacy `.gcn` / `.ges` 文本时，请使用 §13 的独立 legacy 桥接配置。

`boundary = true` 在 v0.4.1 早期草案里写在 algorithm 属性中。**实际上它只是构建标记**：标记该 algorithm 用于边界装配，与核心算法语义无关。语言层已从 algorithm 属性中删除；该桥接段在 `algorithm_marker_boundary = true` 时向生成的 `.gcn` 写入 `boundary = true`，否则不写。

> **本节是临时状态，不长期保留。**。直连 IR 的 Fortran 后端落地后，本节与 §13 一起删除。`[backend.fepg-fortran]` 的合法键中**不**含 `algorithm_marker_boundary` —— 该键只在 §13 出现。

## 第 13 章 `[legacy.fepg-bridge]`（仅历史对照用） {#spec-第-13-章-legacy-fepg-bridge-仅历史对照用}

本节是**独立的桥接配置段**，**不是** `fepg-fortran` 后端专用规范的一部分。它只服务迁移期的逐行对照：把 NML IR 借道 `.gcn` / `.ges` 文本生成路径产出 legacy 文本，与原 FEPG 工具链的产物做行级 diff，以验证数值解等价。NML 正式编译链**不**读取本节任何键。

```toml
[legacy.fepg-bridge]
emit_gcn        = false   # 是否同时输出 .gcn 文本
emit_ges        = false   # 是否同时输出 .ges 文本
algorithm_marker_boundary = false  # 在 emit_gcn = true 时向 .gcn 写入
                                   # `boundary = true` 子句
```

| 键 | 默认值 | 含义 |
|---|---|---|
| `emit_gcn` | `false` | 是否在 NML 生成 Fortran 之外，额外输出 `.gcn` 文本 |
| `emit_ges` | `false` | 是否在 NML 生成 Fortran 之外，额外输出 `.ges` 文本 |
| `algorithm_marker_boundary` | `false` | 在 `emit_gcn = true` 时向 `.gcn` 写入 `boundary = true` 子句 |

**与 `[backend.fepg-fortran]` 的关系。**。后者定义 NML 正式编译链的合法配置；本节定义的是**只对逐行对照有用**的旧文本旁路（sidecar）。两者的键空间互不相交。

## 第 14 章 旧实现迁移记录：桥接流水线 {#spec-第-14-章-旧实现迁移记录-桥接流水线}

**NML 的正式编译链是**：

```text
NML AST -> NML IR -> FortranElementBackend -> .f90
```

这条链路**不**经过 `.ges`、`.mdi`、`.v30`、`.sub`，也**不**读取任何 `[legacy.fepg-bridge]` 配置。`fepg-fortran` 专用规范当前与未来的合法实现都必须走这条路径。

下面记录的中间产物属于**仅供历史逐行对照的桥接链**：

```text
FormulaIr -> .ges -> legacy parser -> .f90
NML AST -> NML IR -> bridge model -> .ges/.mdi/.v30/.sub -> Fortran
```

**这条桥接链不是 `fepg-fortran` 后端专用规范的实现选项。**。它的存在只反映当前实现尚未完成直连 IR 下译；它在任何文档中不应被描述为"当前 NML 后端的下译路径"，而应始终称为"迁移期逐行对照路径"或"历史验证链"。

## 第 15 章 当前支持的核心能力（v0.5 增补） {#spec-第-15-章-当前支持的核心能力-v0-5-增补}

下表描述的是**正式 NML 链**（`NML AST -> NML IR -> FortranElementBackend -> .f90`，见 §14）的覆盖情况。

| 特性 | 在正式 NML 链上的支持情况 |
|---|---|
| `model` 的场和依赖 | 完整 |
| `formula: domain` | 部分，随迁移覆盖逐步增加 |
| `formula: boundary` | 部分 |
| `algorithm` 的 equation 和 solution | 部分 |
| `workflow` 调度与控制流 | 部分 |
| `function` 的纯表达式内联 | 部分 |
| `material` / `parameter` 声明 | 完整（v0.5 起的拆分） |
| `sample(un <- u, layer = iterate)` | 仅 `iterate`（v0.5 新增，参见 [语言规范 §13.3](language-spec.md)）；`previous` / `committed` 本部分未实现，写出即硬错误 |
| `coordinate(...)` 几何坐标声明 | 完整（v0.5 显式化，参见 [语言规范 §13.2](language-spec.md)） |
| algorithm 级 `coef(...)` 重定义 | 完整（v0.5 重定义，参见 [语言规范 §11.4.2](language-spec.md)） |
| `read/write(mhs, str)` | 部分（v0.5 新增；按核名基分立存储） |
| `read/write(unod, ...)` | 通过计算场运行时缓冲支持 |
| 方括号索引 `e[i, j]` | 完整（v0.5 新增；圆括号索引 `e(i, j)` 退役） |
| 内建标准函数 `sqrt` / `abs` / `exp` 等 15 个 | 完整（v0.5 新增）；`frac` 不在此列，见语言规范 §8.5.2 |
| `$name(...)` 外部调用 | 生成 Fortran `call name(...)`（语句位置）或 `x = name(...)`（表达式位置） |
| 非 FEPG 后端下译 | 不属于本部分范围 |

**`sample` 层支持声明**（[语言规范 §13.3](language-spec.md) 要求每个后端专用规范声明）：

| 项 | 本部分的取值 |
|---|---|
| 支持的层集合 | `{ iterate }` |
| 省略 `layer` 时的默认值 | `iterate` |
| 不支持的层 | `previous`、`committed` |

`previous` / `committed` 在语法上合法（三值封闭表见 [EBNF §5.2](ebnf.md)），但本部分当前不提供对应的历史层存储，写出即硬错误——**不得**静默回退到 `iterate`。实现新增层支持时必须同步本节的能力表与本声明表。

## 第 16 章 `.mdi` 旧实现迁移记录 {#spec-第-16-章-mdi-旧实现迁移记录}

> **本节是旧实现迁移记录，不属于默认 NML 后端专用规范。**。见 §14。

`.mdi` 是 mac/FEPG 工具链的 field 和 element 描述产物。NML 在过渡期可能为了桥接兼容而生成它；它的内容原则上应当从 model、formula、algorithm 和 registry IR 推导出来。

要求如下：

1. 命中的 NML formula 注册项应提供 `unknown`、kind、坐标、单元和积分元数据。
2. 没有命中的 NML formula 一律硬错误，**不可用** legacy mflib。
3. manifest 必须记录每个 formula 的 NML 来源路径。

长期方向是：不再把 `.mdi` 作为 NML 必需的语义中间文件。

## 第 17 章 `.ges` 旧实现迁移记录 {#spec-第-17-章-ges-旧实现迁移记录}

> **本节是旧实现迁移记录，不属于默认 NML 后端专用规范。**。见 §14。

`.ges` 是 mac/FEPG 工具链的单元定义产物。NML 在过渡期可能生成它。

桥接规则属于这里，不属于核心语言规范。

### 17.1 `material` 默认值 {#spec-17-1-material-默认值}

NML 允许部分命名默认值：

```nml
material(pe, pv = 0.3, alpha)
```

legacy `.ges` 使用位置式默认值。桥接可以输出到最后一个显式默认值为止，并把缺失位置补成 `0.0`。

这种补位是桥接约束，不是 NML 语言规则。

### 17.2 `vol` 的处理 {#spec-17-2-vol-的处理}

`.ges` 的 func 段是否输出 `vol = 1.0`，取决于与 legacy `.fde` 行为兼容的需要。核心语言只把 `vol` 看成弱形式表达中的积分度量值，如何物化由 FEPG 桥接决定。

### 17.3 func 段顺序 {#spec-17-3-func-段顺序}

桥接生成的 `.ges` func 行可以按 legacy 习惯排序：

1. 积分度量辅助项，例如 `vol`
2. 标量赋值
3. 控制流
4. 导数辅助赋值

这一顺序不属于 NML 源语言语义。

## 第 18 章 `.v30` 与 `.sub` 旧实现迁移记录 {#spec-第-18-章-v30-与-sub-旧实现迁移记录}

> **本节是旧实现迁移记录，不属于默认 NML 后端专用规范。**。见 §14。

mac/FEPG 兼容流水线可能仍会生成 `.v30` 和 `.sub`，作为 mac/FEPG 自身的单元代码生成桥接产物。这些文件不属于核心 NML。

实现规则：

```text
如果实现能够直接从 IR 生成等价 Fortran，则可以跳过这些产物。
```

## 第 19 章 文件与子程序命名约定 {#spec-第-19-章-文件与子程序命名约定}

下列约定仅在 `fepg-fortran` 后端生效，是产物形态的一部分：

| 类别 | 命名 |
|---|---|
| 单元主程序 | `b<el.f90`（如 `bq4.f90`、`bc8.f90`） |
| 单元求解 | `e<el.f90` |
| 边界变换 | `a2gl2.f90`（2 维）、`a2gl3.f90`（3 维） |
| 状态初始化 | `block data bd<elem><formula` |
| 材料历史 `mhs` block data | `bdmhs<基>` （v0.5 增补） |

`a2gl2.f90` / `a2gl3.f90` 由 `BoundaryTransformPlan` 直接生成（不经 `.glt`）。

## 第 20 章 `unod` 与 `mhs` 运行时 {#spec-第-20-章-unod-与-mhs-运行时}

### 20.1 `unod` {#spec-20-1-unod}

`unod` 是 NML 的计算场局部持久状态域（field state）。在 Fortran 桥接模式下，它会映射到生成的运行时缓冲区，例如 `unoda`、`unodb` 等——缓冲区命名沿用 legacy 前缀，属于本部分的产物形态，与语言层的 `unod` 域名无关。

推荐的后端行为是：

1. 在主程序里、完成网格和 case 读入之后，再分配计算场 `unod` 缓冲区。
2. 用基于初始状态层数和节点数的稳定大小。
3. 避免在生成的 U 程序中反复 allocate/deallocate。
4. 在程序退出时统一释放。

这一生命周期属于后端行为。裸 `unod` 始终属于当前计算场：

```nml
read(unod, U1, DU)
write(unod, U1, DU)
```

这等价于 `unod(self)`。当 algorithm 需要更新其他计算场时，必须使用 `#state` 计算场端口，例如 `algorithm exp(#state)` 中的 `write(unod(#state), U)`，由 model 的 `exp(#state = #a)` 决定生成 `unoda`。

### 20.2 `mhs`（v0.5 增补） {#spec-20-2-mhs-v0-5-增补}

`mhs` 是 NML 的抽象材料历史持久域。在 Fortran 直出实现下，它由后端运行时按核名基分立存储（`inelm<基>` / `/s<基>/` / block data `bdmhs<基>`），与 `unod` 共用"运行时服务"语义。`read(mhs, str)` / `write(mhs, str)` 在公式层语义上是材料历史的拷入 / 拷出，在运行时层面映射为：

1. 进入当前积分点时，按 `(num - 1) * ngaus * m + (igaus - 1) * m` 定位当前材料点。
2. 拷入持久存储到工作向量 `str`。
3. 公式读写 `str`。
4. 拷出工作向量 `str` 到持久存储。

后端运行时**不**为 `mhs` 与 `unod` 分别提供抽象——它们都映射到 `runtime_managed` 服务下的同一类载体。具体命名（`inelm<elem>` / `s<elem>` / `bd<elem><formula` 等）属于后端命名惯例，不是语言层名字。

计算场头和公式调用中的参数绑定必须保留在 NML IR 中：前者生成 `AlgorithmStateEdge`，后者生成 `FormulaInputEdge`。当前 FEPG 的 `.gcn` 等遗留描述如果无法表达端口名，桥接层仍必须以 IR/manifest 保存这层信息，不得用依赖列表顺序补猜。

## 第 21 章 外部过程 {#spec-第-21-章-外部过程}

`$name(...)` 在 Fortran 中按调用位置下译：

```fortran
call name(...)          ! 语句位置
x = name(...)           ! 表达式位置
```

语言规范 §8.9 / [EBNF §9.3](ebnf.md) 不为 `$name(...)` 引入签名、effect、依赖库或后端白名单。本部分的义务是**只翻译调用**：

1. 语句位置 → `call name(...)`；表达式位置 → `x = name(...)`。
2. 限定名到目标语言符号的映射由本部分定义（如 `pde.gradev` → Fortran 名字 `pde__gradev` 或模块 `pde` 内的 `gradev`，由构建配置决定）。
3. 不生成接口声明、不生成链接选项、不在 manifest 中记录 `requires_external`。
4. 若过程无法通过生成源、运行时源或链接库被解析到，目标构建在 Fortran 编译/链接阶段失败；NML 不替后端做这件事，也不维护白名单。

示例：

```nml
$dduc(dof, knode, knodef, Eu, ubf1, ddjd)
```

翻译为：

```fortran
call dduc(dof, knode, knodef, Eu, ubf1, ddjd)
```

调用者须确保有一个 Fortran 版 `dduc` 在链接路径中。

## 第 22 章 缺失资源硬错误 {#spec-第-22-章-缺失资源硬错误}

本部分关于资源缺失的总约束已在第一部分 §4 给出（"nml 命令不允许任何公式的 legacy fallback"）。本节只补 FEPG 后端特有的两条说明：

1. **FEPG 工具链自身仍可独立运行 legacy 流程**：`.fde` / `.fbc` / `.ges` / `mac/FEPG` 的 standalone 编译链路与 NML 编译链是**两条独立路径**，不可互相回退；详见第一部分 §4.3。FEPG 后端在做 NML 直连 IR 下译时不会引用 legacy 资源，即使在同一进程内也不会。
2. **静默回退的实际案例**：一份未识别的 formula 默认走 `.fde`，产出的 `.mdi` 与 `ELEMENT-RELATED` 段对不上场间绑定，运行时只在边界条件下露馅——典型"能跑、数值错"，已被 §4.1 的硬错误防御。FEPG 后端在该硬错误线上不再添加 FEPG 专属行为。

`E-FORMULA-NOT-REGISTERED`、`E-ALGORITHM-NOT-FOUND`、`E-WORKFLOW-NOT-FOUND` 等具体码名沿用第一部分 §2。

## 第 23 章 非目标 {#spec-第-23-章-非目标}

本部分不标准化以下内容：

1. 把 GiD 规定为 NML 必需 I/O 模型。
2. 把 VTK 规定为 NML 必需结果格式。
3. 把 `.ges` 规定为永久的语义 IR。
4. 为非 Fortran 后端规定 Fortran 专用内存布局。
5. `elem` / `quad` 取值的语义、材料状态形状与作用域——那些属于语言层。

---

## 附录 A 与规范正文的引用约定 {#spec-附录-a-与规范正文的引用约定}

| 规范提到什么 | 本文件何处给出 |
|---|---|
| "硬错误" / "软警告" | §1.1 |
| 一个具体诊断码（如 `E-CHAIN-DERIV`、`E-INDEX-PAREN-RETIRED`） | §2.1 |
| "缺失资源必须硬错误" | §4 |
| "接受准则" | §3 |
| manifest 字段 | §5 |
| 后端专有行为（复数下译、状态布局、外部过程） | 第二部分 §8 起 |
