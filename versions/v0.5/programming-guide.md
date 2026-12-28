---
id: v0.5-programming-guide
title: NML 编程指南
status: draft
nml_version: '0.5'
updated: '2026-09-14'
canonical: /v0.5/programming-guide/
translation: false
---

# NML 编程指南 v0.5-draft

状态：草案  
基线：NML v0.5-draft  
更新时间：2026-09-14

---

## 本指南的读法 {#spec-本指南的读法}

这是一本**问题驱动**的指南。每一章都从"要解决的物理问题是什么"出发，写出它的控制方程与弱形式，再展示 NML 怎样把这段数学落成代码。语法细节只在该出现的地方出现，完整的规则在 [NML 语言规范](language-spec/index.md)里。

### 语料来源 {#spec-语料来源}

本指南的**每一段代码都逐字取自** nml运行时目录下的 `.nml` 源文件。这个目录的分工是：

| 目录                   | 层次       | 内容                                                                                    |
| -------------------- | -------- | ------------------------------------------------------------------------------------- |
| **`models/`** | **完整程序** | 23 个可求解的 `model`，是全部示例的**总源头**                                                        |
| `formula/`           | 资源       | 公式——按物理问题分目录（`heat` / `laplace` / `solid` / `ns` / `dam` / `emf` / `convect` / `fbc`） |
| `element/`           | 资源       | 单元（`q4` / `q9` / `t3` / `c8` / `lh2` / `w4` …）                                        |
| `quadrature/`        | 资源       | 求积规则（`gauss.g2` / `lobatto.q4` / `mid.t3` …）                                          |
| `algorithm/`         | 资源       | 代数求解步（`ell` / `parb` / `newmark` / `wave` / `str` / `exp` …）                          |
| `workflow/`          | 资源       | 调度与时间推进（`imp` / `nimp` / `bft` / `cbs` / `str` …）                                     |
| `function/pdelib/`   | 资源       | 函数库（`calculus.xy` / `calculus.rz` …）                                                  |

legacy 的 `mflib/`（`.fde` / `.fbc` / `.ges`）、`mac/`、`sch/`、`ges/` **不是**本指南示例的来源——它们是这些 `.nml` 的**迁移来源**。示例里以 `// legacy:`、`// source:` 开头的注释标注的就是这层对应关系，供对照查阅，代码本身来自上表的 `.nml` 文件。

**没有构造的示例。** 上一版指南里为讲解而编造的 `model` 骨架已全部替换为 `models/` 的真实程序。

### 术语 {#spec-术语}

*用****弱形式****，不用"弱式"。单元称****单元****，不称"元素资源"。`stif` 是 `stiffness` 的四字符缩写，v0.5 起两者等价——真实语料一律写 `stif`，本指南引用时保持原样。*

`formula` 称**公式**（域公式 / 边界公式 / 内联公式），不称「形式」——「形式」只留给弱形式、强形式、规范形式这类独立词。按积分域划分公式时说**域公式 / 边界公式**（在 $\Omega$ 上积分 / 在 $\partial\Omega$ 上积分），不说"体积公式 / 面公式"——后者在二维、一维问题里维数讲不通（二维的域积分是面积分），且与"体单元""体积力""体积塑性应变"等既有词撞名。`vol` 是**积分测度因子**（见第 4 章），它只是坐标系的测度因子，不是体积，也不代表"这个公式是体公式"。

术语的完整定义、中英文对照，以及按代码标识与旧称反查的索引，见[术语与用语规范](terminology.md)——**本指南的用词以该文件为准**。

---

## 目录 {#spec-目录}

**第一部分　入门：从物理问题到第一个程序**

- 第 1 章　有限元程序到底在算什么
- 第 2 章　第一个程序：二维稳态热传导
- 第 3 章　弱形式三元组 `mass` / `stif` / `load`
- 第 4 章　坐标系与积分测度因子：同一个问题的十一种写法

**第二部分　核心建模能力**

- 第 5 章　边界条件
- 第 6 章　时间相关：抛物型方程
- 第 7 章　向量场与多未知量：线弹性与应力恢复
- 第 8 章　结构动力学：波动与 Newmark
- 第 9 章　非线性：材料、几何、边界
- 第 10 章　状态与历史：`unod`、`mhs`、`::state`

**第三部分　复杂应用**

- 第 11 章　不可压缩流动：斯托克斯与 CBS 分裂
- 第 12 章　对流-扩散与多场耦合
- 第 13 章　电磁场：a-φ 法与复数
- 第 14 章　热-力耦合家族

**第四部分　扩展语言能力**

- 第 17 章　函数库 `function`
- 第 18 章　算法 `algorithm`
- 第 19 章　工作流 `workflow`

**附录**

- 附录 A　物理方程 → NML 速查
- 附录 B　常见错误与纠正
- 附录 C　语料索引：23 个模板对照表

---

---

# 第一部分　入门：从物理问题到第一个程序

## 第 1 章　有限元程序到底在算什么 {#spec-第-1-章-有限元程序到底在算什么}

### 1.1 三层数学，一次转换 {#spec-1-1-三层数学-一次转换}

一个稳态热传导问题，物理学家这样描述它：

> 一块二维区域上，热源强度为 $q$，导热系数为 $k$，求温度分布 $u$。

这句话要经过三层数学才变成计算机能解的方程组：

| 层次       | 形式    | 内容                                                                                                |
| -------- | ----- | ------------------------------------------------------------------------------------------------- |
| **强形式**  | 偏微分方程 | $-\nabla\cdot(k\nabla u) = q$ ，配边界条件                                                              |
| **弱形式**  | 积分恒等式 | 对任意试探函数 $w$：$\int_\Omega k\nabla u\cdot\nabla w\,d\Omega = \int_\Omega q w\,d\Omega + \text{边界项}$ |
| **离散系统** | 线性代数  | $A\,U = F$ ，其中 $A_{ij} = \int_\Omega k\nabla\varphi_i\cdot\nabla\varphi_j\,d\Omega$               |

有限元方法的工作量集中在**第二层到第三层**：把弱形式里的每个积分项，用单元上的数值积分算成矩阵和向量。

NML 的设计判断是：**第一层到第二层的转换由人做，第二层到第三层的转换由代码生成器做**。所以你在 NML 里写的不是"循环遍历单元、装配矩阵"，而是**弱形式本身**。

### 1.2 NML 的资源分工 {#spec-1-2-nml-的资源分工}

一个 NML 程序由四类**领域资源**组成，各自管一件事：

| 资源 | 回答的问题 | 对应上面的哪层 |
| --- | --- | --- |
| `formula` | 弱形式是什么 | 弱形式 |
| `model` | 有哪些计算场、用什么单元与积分规则、依赖关系是什么 | 离散空间 + 项目组织 |
| `algorithm` | 装配成什么代数系统、怎么更新解 | 离散系统 + 求解步 |
| `workflow` | 按什么顺序推进、推进多少步 | 时间推进 / 多场调度 |

`model` 把这四类绑成一个可求解的整体。

另有两类资源不在「领域资源」之列：

- `function` 是**通用程序单位**——具名的可复用计算，供各类资源调用，本身不承载领域语义；
- `element` / `quadrature` 不是核心语言的顶层资源，它们由**离散化专用规范**提供，`model` 只按逻辑名引用。

所以「顶层资源五种」（`formula` / `model` / `algorithm` / `workflow` / `function`）与「领域资源四类」并不矛盾：前者是语法计数，后者是领域概念。

这个划分不是形式主义。判据是：**换一个物理问题只改 `formula`；换单元只改 `element`；换时间积分格式只改 `algorithm`；换推进策略只改 `workflow`。** 你会在后面的章节里反复看到这一点——比如同一个 `heat` 公式，配 `ell` 就是稳态，配 `parb` 就是瞬态；同一批弹性公式，配 `wave` 与配 `newmark` 是两套完全不同的时间积分。

### 1.3 一个反例：什么不该写进 NML {#spec-1-3-一个反例-什么不该写进-nml}

初学者的典型误解是以为 NML 里要写单元循环。不写。下面这段**不是** NML：

```text
for each element:
    for each gauss point:
        compute Jacobian, shape function gradients
        accumulate into global matrix
```

这些是代码生成器的事，在每个后端里写一次。NML 只写：

```nml
stif = ek * vol * ([u/x; u/x] + [u/y; u/y])
```

这一行既是弱形式 $\int_\Omega k\left(\frac{\partial u}{\partial x}\frac{\partial w}{\partial x} + \frac{\partial u}{\partial y}\frac{\partial w}{\partial y}\right)d\Omega$ 的完整表达，也是后端生成三重循环装配代码的唯一依据。

---

## 第 2 章　第一个程序：二维稳态热传导 {#spec-第-2-章-第一个程序-二维稳态热传导}

### 2.1 物理问题 {#spec-2-1-物理问题}

考虑二维区域 $\Omega$ 上的稳态热传导。温度 $u$ 满足

$-\nabla\cdot(k\nabla u) = q \quad \text{in } \Omega$

边界 $\partial\Omega$ 上给出环境温度 $u_b$ 与换热系数 $\alpha$：

$-k\frac{\partial u}{\partial n} = \alpha(u - u_b) \quad \text{on } \partial\Omega$

取试探函数 $w$，分部积分后得到弱形式：

$\int_\Omega k\,\nabla u\cdot\nabla w\,d\Omega \;+\; \int_{\partial\Omega} \alpha\,u\,w\,d\Gamma \;=\; \int_\Omega q\,w\,d\Omega \;+\; \int_{\partial\Omega} \alpha\,u_b\,w\,d\Gamma$

这个等式有四个积分项，每一项在 NML 里都有一一对应的落点。

### 2.2 完整程序 {#spec-2-2-完整程序}

`fepg/models/heat.nml`，**逐字引用**：

```nml
model heat
  coor = xy
  elem = q4
  quad = g2

  field
    #a ell
      heat
      hfbc
    end
  end

  workflow
    imp(#a)
  end
end
```

这就是全部。十行（不数 `end` 与空行）。下面逐段读。

### 2.3 `model` 头：三件事 {#spec-2-3-model-头-三件事}

```nml
model heat
  coor = xy
  elem = q4
  quad = g2
```

| 属性           | 含义   | 物理意义                                    |
| ------------ | ---- | --------------------------------------- |
| `coor = xy`  | 坐标系  | 二维笛卡尔。决定 $\nabla$ 怎么写、积分元 $d\Omega$ 怎么算 |
| `elem = q4`  | 单元   | 四节点双线性四边形。决定近似空间                        |
| `quad = g2` | 求积规则 | 每方向 2 点高斯。决定积分精度                        |

这三项**都会改变离散结果本身**，后端不得自行选择或替换。`elem` 与 `quad` 只写逻辑名，不写资源定义——单元和求积规则是离散化专用规范提供的资源。

对照 `models/laplace.nml`，它连 `quad` 都不写：

```nml
model laplace
  coor = xy
  elem = q4
  field
    #a ell
      lapla
    end
  end
  workflow
    imp(#a)
  end
end
```

省略时用单元 `q4` 的默认规则（资源目录见《标准库参考》）。多数模板显式写 `quad = g2`，是建模者主动选择内部求积点，不是默认值。

### 2.4 计算场：公式 + 算法 {#spec-2-4-计算场-公式-算法}

```nml
  field
    #a ell
      heat
      hfbc
    end
  end
```

`#a` 是**计算场引用**，`ell` 是这个计算场用的**算法**，`heat` 与 `hfbc` 是这个计算场装配的**公式**。

外层的 `field … end` 是计算场声明的容器：一个 `model` 至多一个 `field` 块，多个场必须写进同一块，没有场时整块省略。把场声明直接写在 `model` 体下（不套 `field`）是废弃的兼容写法——解析器仍接受，新代码不得使用。

计算场是 NML 的核心组织单位：一个计算场 = 一组未知量 + 一个算法 + 若干公式贡献。这里的 `#a` 只有一个未知量（温度 `u`），用 `ell`（椭圆型稳态求解）。

一个计算场里可以挂多个公式。`heat` 是**域公式**（在 $\Omega$ 上积分），`hfbc` 是**边界公式**（在 $\partial\Omega$ 上积分）——两者的弱形式项装配进**同一个**代数系统。下文一律用"域/边界"这对词，不用"体/面"。

### 2.5 域公式 `heat` {#spec-2-5-域公式-heat}

`fepg/formula/heat/heat.xy.nml`，**逐字引用**：

```nml
// legacy: elmlib "heat heat\ heat fde"
// source: mflib/heat/heatxy.fde
formula heat
  coor(x, y)
  unknown(u)
  material(ek = 1.0, ec = 1.0, q = 0.0)

  // 体积因子。对应 legacy `@l vol.xy n` -> `$c6 vol = 1.0`
  // (见 mac-samples/heat/c/heat.fde:18 与 heat.pde:16)
  vol = vol.xy()

  mass = ec * vol
  stif = ek * vol * (
    [u/x; u/x] + [u/y; u/y]
  )
  load = q * vol * [u]
end
```

逐行对照 §2.1 的弱形式：

| NML                                     | 数学                                            | 说明              |
| --------------------------------------- | --------------------------------------------- | --------------- |
| `coor(x, y)`                            | $x, y$                                        | 声明坐标变量，导数针对它们定义 |
| `unknown(u)`                            | $u$                                           | 未知量，$w$ 是它的试探函数 |
| `material(ek, ec, q)`                   | $k, \rho c, q$                                | 材料参数，带默认值       |
| `vol = vol.xy()`                        | $d\Omega$ 的测度因子                               | 见第 4 章          |
| `stif = ek*vol*([u/x;u/x] + [u/y;u/y])` | $\int_\Omega k\nabla u\cdot\nabla w\,d\Omega$ | 刚度项             |
| `load = q*vol*[u]`                      | $\int_\Omega q\,w\,d\Omega$                   | 载荷项             |
| `mass = ec*vol`                         | $\int_\Omega \rho c\,u\,w\,d\Omega$           | 质量项             |

三个细节必须说清楚：

**一、`u/x` 是微分，不是除法。** 在 `formula` 里，当右操作数是 `coor(...)` 声明的坐标变量、左操作数是未知量时，`/` 一律解读为偏导 $\partial u/\partial x$。想在公式里写真除法要显式写 `frac(u, r)`。不在 `formula` 里（如 `algorithm` / `function` 体）`/` 恒为除法。

**二、`[u]` 与 `[a; b]` 是弱形式记号，不是数组下标。** `[u]` 是线性形式 $\int (\cdot)\,w\,d\Omega$，`[a; b]` 是双线性形式，两项分别取试探函数与检验函数。索引数组用方括号 `e[1, 1]`，形态不同（第 3 章）。

**三、`mass` 写了但在本例里不起作用。** `ell` 算法的方程是 `matrix = [S]` / `force = [F]`，只取刚度与载荷。质量项被装配但没进方程——它对瞬态问题才是必需的（第 6 章）。这不是冗余：`heat` 这个公式要能同时服务稳态和瞬态两个模型，`ec` 是它的物理参数，抽掉就破坏了公式的完整性。

### 2.6 边界公式 `hfbc` {#spec-2-6-边界公式-hfbc}

`fepg/formula/heat/hfbc.xy.nml`，**逐字引用**：

```nml
// legacy: elmlib "hfbc heat\ heat fbc"
// source: mflib/heat/heatxy.fbc
formula hfbc: boundary
  coor(x)
  unknown(u)
  material(alpha = 1.0, eb = 0.0)

  mass = 0.0
  stif = alpha * [u; u]
  load = eb * [u]
end
```

对照弱形式的边界项：

- `stif = alpha * [u; u]`　→　$\int_{\partial\Omega}\alpha\,u\,w\,d\Gamma$
- `load = eb * [u]`　→　$\int_{\partial\Omega}\alpha\,u_b\,w\,d\Gamma$，其中 `eb` 就是 $\alpha u_b$ 的合并量

`: boundary` 标记说明这是边界形式，在后一维的边界单元上积分。注意 `coor(x)` 只有一个坐标——边界的局部参数坐标是一维的。

`mass = 0.0` 是显式的零。边界形式也要给出完整的三元组，缺哪一律按"该贡献槽无贡献"处理，不要省略成让后端猜。

### 2.7 工作流：一句话的调度 {#spec-2-7-工作流-一句话的调度}

```nml
  workflow
    imp(#a)
  end
```

`imp` 是 `workflow` 资源。`fepg/workflow/imp.nml`，**逐字引用**：

```nml
// workflow imp — legacy: maclib #imp
// 隐式求解: START a / SOLVc a
workflow imp(#a)
  start(#a)
  solve(#a)
end
```

两件事：初始化场 `#a`，求解一次。稳态问题只需要这两步。

### 2.8 把程序跑起来 {#spec-2-8-把程序跑起来}

`model heat` 对应的后端产物是 FEPG 的 Fortran/C 生成器输入。模型本身不规定网格、材料数值和边界集合——那些由 `mesh` / `mat` / `bc` 三个逻辑域在运行时读入（第 19 章）。

这意味着**同一个 `model` 换一套网格和材料数值就是另一个算例**。NML 描述的是方程与离散，不是算例数据。这是 NML 与"写一个具体算例的脚本"最本质的区别。

---

## 第 3 章　弱形式三元组 `mass` / `stif` / `load` {#spec-第-3-章-弱形式三元组-mass-stif-load}

### 3.1 为什么是三个贡献槽 {#spec-3-1-为什么是三个贡献槽}

几乎所有有限元弱形式都可以整理成这个形状：

$\underbrace{M\ddot{u}}_{\text{mass}} \;+\; \underbrace{C\dot{u}}_{\text{damp}} \;+\; \underbrace{K u}_{\text{stif}} \;=\; \underbrace{F}_{\text{load}}$

于是 NML 让公式填写四个贡献槽：`mass` / `damp` / `stif` / `load`。它们不是"矩阵"而是**弱形式的四个双线性（或线性）型**，后端按算法需要把它们装配成矩阵和向量。

| 贡献槽    | 数学角色     | 典型项                           |
| ------ | -------- | ----------------------------- |
| `mass` | 时间导数项的内积 | $\int \rho c\,u\,w$           |
| `damp` | 一阶时间导数项  | $\int \rho\alpha\,u\,w$       |
| `stif` | 空间算子项    | $\int k\nabla u\cdot\nabla w$ |
| `load` | 载荷贡献     | $\int q\,w$                   |

`damp` 可省略，其余三个常见。

### 3.2 `[u]` 与 `[a; b]` {#spec-3-2-u-与-a-b}

`[a; b]` 叫**弱形式配对**。分号两侧是两个"操作数"，每个操作数可以是：

- 未知量本身　`[u; u]`　→　$\int u\,w$
- 未知量的导数　`[u/x; u/x]`　→　$\int \frac{\partial u}{\partial x}\frac{\partial w}{\partial x}$
- 命名中间量　`[exx; exx]`　→　$\int \varepsilon_{xx}\,\delta\varepsilon_{xx}$

`[u]` 是**线性项**，只有一个操作数，等价于 $\int (\cdot)\,w$。它只出现在 `load` 里——右端项是一次的。

命名中间量是关键的表达手段。看 `formula/solid/elastic/del.xy.nml`（第 7 章详述）的写法：

```nml
  exx = u/x
  eyy = v/y
  exy = u/y + v/x
  ...
  stif = fact*((1.0-pv)*[exx;exx] + pv*[exx;eyy] + pv*[eyy;exx] + (1.0-pv)*[eyy;eyy]) + shear*fact*[exy;exy]
```

先给应变分量起名，再用名字装配。这样 `stif` 一行就是本构矩阵的直译，而不是一坨导数表达式。

### 3.3 测度因子与求积系数：别重复乘 {#spec-3-3-测度因子与求积系数-别重复乘}

这是最容易搞错的地方。**`vol` 只提供坐标系的测度因子，单元的雅可比行列式与求积系数由装配侧自动乘入。**

`fepg/function/pdelib/calculus.xy.nml` 里的权威注释，逐字引用：

```nml
// vol.xy() = 1.0 -- 体积因子,对应 legacy `ges/pde.lib` 的
// `sub vol.xy() / $c6 vol = 1.0 / end vol.xy`。
//
// `vol` 是**坐标系自身的度量因子**,不是单元 Jacobian。legacy 全族为证:
//   vol.x / vol.xy / vol.xyz            -> 1.0
//   vol.r / vol.ro / vol.roz / vol.rz   -> r
//   vol.oz                              -> r
//   vol.s                               -> r*r
//   vol.rs / vol.rso / vol.so           -> r*r*sin(s)
// 也就是笛卡儿 1、轴对称 r、球坐标 r²sin(s)。单元的 `det*gaus` 由装配侧
// 另行乘入,与 `vol` 是两个量。
//
// 所以 `1.0` 对**任意网格**都是忠实的,不是"q4 + 单位正方形下的硬编码",
// 也不需要"后续扩展为 det/gaus" ——那样做会把单元 Jacobian 乘两遍。
// (此处原注释即如此误述,2026-09-11 依 pde.lib:956-978 更正。)
function vol.xy()
  coor(x, y)
  return 1.0
end
```

所以 `vol.xy()` 返回常数 `1.0` 并**不**意味着"假设单元是单位正方形"。它说的是：笛卡尔坐标下 $d\Omega = dx\,dy$，测度因子为 1；剩下的 $\det J \cdot w_{\text{gauss}}$ 由装配器统一乘。

推论：**每个弱形式项都要显式乘 `vol`**，因为项里不含求积系数。这正是为什么 `heat` 里写的是 `ek * vol * ([u/x;u/x] + ...)` 而不是 `ek * ([u/x;u/x] + ...)`。

### 3.4 多未知量时的定向贡献槽 {#spec-3-4-多未知量时的定向贡献槽}

单未知量时 `mass = ec * vol` 就够了——它会归一化为 `ec * vol * [u; u]`。

多未知量时必须说清哪个未知量对应哪份质量。看 `formula/ns/splitting/cbs/fem/stokefem.xy.nml`（第 11 章详述）**逐字引用**的片段：


```nml
  // 定向质量:u/v 各自 rou*vol,p 为 0(由 build_mass_damp_spec 自动补 0)
  // 对齐 legacy `mass %1 rou*vol rou*vol 0 0`(cbs/f/stokefem.pde:28)
  mass(u, v) = rou*vol
```

`mass(u, v) = rou*vol` 的含义是：对 `u` 和 `v` 各给一份 `rou*vol` 的质量，其余未知量（这里是压力 `p`）为零。压力在 CBS 分裂里没有时间导数项，这个"零"是物理事实，不是省略。

同一文件里 `damp` 也用同样写法：

```nml
  mass(u, v) = rou*vol
  damp(u, v) = rou*alpha*vol
```

### 3.5 常见弱形式 → NML 对照 {#spec-3-5-常见弱形式-nml-对照}

| 弱形式项                                                                         | NML                                         |
| ---------------------------------------------------------------------------- | ------------------------------------------- |
| $\int_\Omega c\,u\,w\,d\Omega$                                               | `c * vol * [u; u]`                          |
| $\int_\Omega f\,w\,d\Omega$                                                  | `f * vol * [u]`                             |
| $\int_\Omega k\nabla u\cdot\nabla w\,d\Omega$（2D）                            | `k * vol * ([u/x;u/x] + [u/y;u/y])`         |
| $\int_\Omega \nabla u\cdot\nabla w\,d\Omega$（3D）                             | `vol * ([u/x;u/x] + [u/y;u/y] + [u/z;u/z])` |
| $\int_\Omega \sigma : \delta\varepsilon\,d\Omega$                            | 见第 7 章 `del.xy`                             |
| $\int_\Omega (\nabla\cdot\mathbf{v})\,q\,d\Omega$                            | `[div; p] * vol`                            |
| $\int_\Omega (\nabla\times\mathbf{a})\cdot(\nabla\times\mathbf{w})\,d\Omega$ | `[curla;curla] * ec`                        |

---

## 第 4 章　坐标系与积分测度因子：同一个问题的十一种写法 {#spec-第-4-章-坐标系与积分测度因子-同一个问题的十一种写法}

### 4.1 换坐标系要改什么 {#spec-4-1-换坐标系要改什么}

拉普拉斯算子 $-\nabla^2 u = f$ 的弱形式是 $\int \nabla u\cdot\nabla w\,d\Omega$。在不同坐标系里，$\nabla$ 的分量不同，$d\Omega$ 也不同。

好消息是：**NML 里只需改两处——`coor(...)` 的坐标变量表，和 `vol` 的测度因子函数。** 其余结构不变。

`fepg/formula/laplace/` 下有 11 个变体，全部逐字引用在下面。先看三个笛卡尔的：

```nml
// formula/laplace/lapla.x.nml
formula lapla
  coor(x)
  unknown(u)
  material(f = 0.0)

  // 体积因子。legacy `@l vol.x n`
  vol = vol.x()
  mass = vol
  stif = vol * [u/x; u/x]
  load = f * vol * [u]
end
```

```nml
// formula/laplace/lapla.xyz.nml
formula lapla
  coor(x, y, z)
  unknown(u)
  material(f = 0.0)

  // 体积因子。legacy `@l vol.xyz n`
  vol = vol.xyz()
  mass = vol
  stif = vol * (
    [u/x; u/x] + [u/y; u/y] + [u/z; u/z]
  )
  load = f * vol * [u]
end
```

一维到三维，只是 `coor` 加变量、`stif` 加项、`vol` 换后缀。

### 4.2 轴对称：为什么 `vol.rz()` 返回 `r` {#spec-4-2-轴对称-为什么-vol-rz-返回-r}

二维轴对称问题（$r$ 为径向、$z$ 为轴向）的积分元是 $d\Omega = r\,dr\,dz$（在 $(r,z)$ 平面上即面积元）。所以：

```nml
// formula/laplace/lapla.rz.nml
formula lapla
  coor(r, z)
  unknown(u)
  material(f = 1.0)

  // 体积因子。legacy `@l vol.rz n` -> `$c6 vol = r`
  vol = vol.rz()
  mass = vol
  stif = vol * (
    [u/r; u/r] + [u/z; u/z]
  )
  load = f * vol * [u]
end
```

关键在这里：**梯度项的写法与笛卡尔完全一样**（`u/r` 是 $\partial u/\partial r$），$r$ 这个因子**只**通过 `vol` 进入。这与数学完全一致——轴对称拉普拉斯算子的弱形式就是

$\int \left(\frac{\partial u}{\partial r}\frac{\partial w}{\partial r} + \frac{\partial u}{\partial z}\frac{\partial w}{\partial z}\right) r\,dr\,dz$

$r$ 是测度的一部分，不是导数的一部分。

`u/r` 会不会被误读成"u 除以 r"？不会。§2.5 说过判据：`/` 是不是微分，只看**左操作数的角色**和**右操作数是不是 `coor(...)` 声明的坐标变量**，与坐标系是笛卡尔还是轴对称无关。`r` 在 `coor(r, z)` 里声明了，所以 `u/r` 恒为 $\partial u/\partial r$。

### 4.3 完整坐标系表 {#spec-4-3-完整坐标系表}

`fepg/formula/laplace/` 的全部 11 个变体：

| 文件              | `coor(...)` | `vol` 函数    | 测度因子        | 坐标系           |
| --------------- | ----------- | ----------- | ----------- | ------------- |
| `lapla.x.nml`   | `(x)`       | `vol.x()`   | $1$         | 一维笛卡尔         |
| `lapla.xy.nml`  | `(x, y)`    | `vol.xy()`  | $1$         | 二维笛卡尔         |
| `lapla.xyz.nml` | `(x, y, z)` | `vol.xyz()` | $1$         | 三维笛卡尔         |
| `lapla.r.nml`   | `(r)`       | `vol.r()`   | $r$         | 球对称径向         |
| `lapla.rz.nml`  | `(r, z)`    | `vol.rz()`  | $r$         | 轴对称柱坐标        |
| `lapla.ro.nml`  | `(r, o)`    | `vol.ro()`  | $r$         | 极坐标           |
| `lapla.roz.nml` | `(r, o, z)` | `vol.roz()` | $r$         | 柱坐标           |
| `lapla.s.nml`   | `(r)`       | `vol.s()`   | $r^2$       | 球面径向          |
| `lapla.rs.nml`  | `(r, s)`    | `vol.rs()`  | $r^2\sin s$ | 球坐标           |
| `lapla.rso.nml` | `(r, s, o)` | `vol.rso()` | $r^2\sin s$ | 球坐标           |
| `lapla.so.nml`  | `(s, o)`    | `vol.so()`  | $r^2\sin s$ | 球面（$r$ 为材料参数） |

测度因子一列来自 `calculus.xy.nml` 里对 legacy 全族的权威归纳。

注意 `lapla.so.nml` 的特殊处——球面上 $r$ 不再是坐标变量而是材料参数：

```nml
// formula/laplace/lapla.so.nml
formula lapla
  coor(s, o)
  unknown(u)
  material(r = 1.0, f = 1.0)

  // 体积因子。legacy `@l vol.so n`
  vol = vol.so()
  mass = vol
  stif = vol * (
    [u/s; u/s] + [u/o; u/o]
  )
  load = f * vol * [u]
end
```

### 4.4 命名约定 {#spec-4-4-命名约定}

坐标后缀用单字母拼接：`x` / `y` / `z` 笛卡尔，`r` 径向，`z` 轴向，`s` 与 `o` 是角向。`vol.<后缀>()` 与 `coor(...)` 的变量表必须一致——这是靠命名约定维系的一致性，语言层不强制，但后端按名字解析。

公式文件名也带后缀（`heat.xy.nml` / `heat.rz.nml` / `heat.xyz.nml`）。同名不同后缀的公式是**同一物理问题的不同坐标实现**，`model` 里的 `coor = xy` 决定用哪一个。

### 4.5 一个练习：把 `heat` 改成轴对称 {#spec-4-5-一个练习-把-heat-改成轴对称}

`fepg/formula/heat/heat.rz.nml`，逐字引用：

```nml
// legacy: elmlib "heat heat\ heat fde"
// source: mflib/heat/heatrz.fde
formula heat
  coor(r, z)
  unknown(u)
  material(ek = 1.0, ec = 1.0, q = 0.0)

  // 体积因子。legacy `@l vol.rz n`
  vol = vol.rz()
  mass = ec * vol
  stif = ek * vol * (
    [u/r; u/r] + [u/z; u/z]
  )
  load = q * vol * [u]
end
```

与 `heat.xy.nml` 的差异只有三行：`coor(r, z)`、`vol.rz()`、导数变量改名。**弱形式的结构、材料参数的含义、贡献槽的组织完全不变。**

这就是 NML 分层设计的收益：坐标系是"几何"，弱形式是"物理"，两者在代码里是正交的。

---

---

# 第二部分　核心建模能力

## 第 5 章　边界条件 {#spec-第-5-章-边界条件}

### 5.1 三类边界条件在弱形式里长什么样 {#spec-5-1-三类边界条件在弱形式里长什么样}

回到 §2.1 的稳态热传导，分部积分后多出来的边界项是

$\int_{\partial\Omega} k\frac{\partial u}{\partial n} w\,d\Gamma$

怎么处理这一项，决定了三类边界条件：

| 类型                | 条件                                                | 边界项的处理                                           |
| ----------------- | ------------------------------------------------- | ------------------------------------------------ |
| **本质**（狄利克雷，Dirichlet） | $u = \bar u$                                      | 边界项不进方程；约束直接施加到代数系统                              |
| **自然**（诺伊曼，Neumann）   | $-k\frac{\partial u}{\partial n} = g$             | 边界项变成载荷 $\int g\,w\,d\Gamma$                     |
| **罗宾**（对流，Robin）     | $-k\frac{\partial u}{\partial n} = \alpha(u-u_b)$ | 边界项拆成刚度 $\int\alpha u w$ + 载荷 $\int\alpha u_b w$ |

上表的对应是**典型情形而非等同关系**：哪一类条件在给定弱形式中成为本质条件，取决于所选弱形式与函数空间（例如含导数的条件未必是自然条件）。
罗宾条件同时进双线性形式与线性形式两侧（本行已把 Cauchy 形式的通量归到左侧写成 $-k\partial_n u$），**不归入自然边界条件**。完整定义见术语规范 §1.2。

在 NML 里，**自然边界与对流边界写成边界公式**（`formula ... : boundary`），**本质边界不写公式**，由 model 的 `essential` 属性与 `bc` 逻辑域共同决定。

### 5.2 自然边界：面力 `stres` {#spec-5-2-自然边界-面力-stres}

二维弹性体在边界上受面力 $\mathbf{t} = (f_u, f_v)$，弱形式右端多一项 $\int \mathbf{t}\cdot\mathbf{w}\,d\Gamma$。

`fepg/formula/fbc/stres.xy.nml`，**逐字引用**：

```nml
// legacy: elmlib "stres fbc\ stres fbc"
// source: mflib/fbc/stresxy.fbc
formula stres: boundary
  coor(x)
  unknown(u, v)
  material(fu = 0.0, fv = 100.0)

  mass = 0.0
  damp = 0.0
  stif = 0.0*[u;u]
  load = [u]*fu + [v]*fv
end
```

- `load = [u]*fu + [v]*fv`　→　$\int (f_u w_u + f_v w_v)\,d\Gamma$
- `stif = 0.0*[u;u]`　**显式写零刚度**。这是有意的：面力不改变刚度矩阵，但要让后端知道这个边界形式仍然注册了 `u` 的自由度。写成 `0.0*[u;u]` 而不是省略，语义是"刚度为零的双线性形式"，不是"没有刚度项"。
- `unknown(u, v)` 必须与所挂载计算场的未知量一致——边界形式要能找到它贡献的自由度。

三维版本 `fepg/formula/fbc/stres.xyz.nml`，逐字引用：

```nml
formula stres: boundary
  coor(x, y)
  unknown(u, v, w)
  material(fu = 0.0, fv = 0.0, fw = 100.0)

  mass = 0.0
  damp = 0.0
  stif = 0.0*[u;u]
  load = [u]*fu + [v]*fv + [w]*fw
end
```

注意 `coor(x, y)`：**三维体的边界面是二维的**，边界形式的局部参数坐标只有两个。这是边界形式最容易写错的地方——`coor` 声明的是**边界积分域自身**的参数坐标维数，不是父单元的维数。

### 5.3 对流边界：`hfbc` {#spec-5-3-对流边界-hfbc}

已在 §2.6 见过。`fepg/formula/heat/hfbc.xy.nml`：

```nml
formula hfbc: boundary
  coor(x)
  unknown(u)
  material(alpha = 1.0, eb = 0.0)

  mass = 0.0
  stif = alpha * [u; u]
  load = eb * [u]
end
```

$\int_{\partial\Omega}\alpha u w$ 进刚度，$\int_{\partial\Omega}\alpha u_b w$ 进载荷（`eb` 就是合并后的 $\alpha u_b$）。

### 5.4 一般罗宾与罚式本质边界 {#spec-5-4-一般罗宾与罚式本质边界}

`fepg/formula/fbc/heatfbc.xy.nml` 与 `heatbc.xy.nml`，逐字引用：

```nml
formula heatfbc: boundary
  coor(x)
  unknown(u)
  material(eh = 1.0e-6, ef = 4.0e-4)

  mass = 0.0
  stif = eh * [u; u]
  load = ef * [u]
end
```

结构与 `hfbc` 完全同形：边界上的线性项系数 `eh`、常值通量 `ef`。

$\int_{\partial\Omega} \left(e_h\,u - e_f\right) w\,d\Gamma$

当 `eh` 取大值时，这一项就是**罚函数式的本质边界**——刚度项压倒其余项，迫使 $u \approx e_f/e_h$。公式库里的 `1.0e-6` / `4.0e-4` 只是占位默认值。

> **默认值不是物理值。** 公式库里的 `material` 默认值是"库默认占位"，真正的物理数值由 `mat` 逻辑域在运行时喂入。这一点在 `formula/emf/3d/harmonic/decouple/afia.xyz.nml` 里说得很清楚：样本 `.pde` 里的 `5.96e7`、`8.8541878e-12` 是**示例物理值**，由 `.io` 喂入，公式库只用库默认占位。

### 5.5 边界上的几何坐标：`coordinate(..., source = parent)` {#spec-5-5-边界上的几何坐标-coordinate-source-parent}

有些边界项需要**父单元的物理坐标**。轴对称问题里边界积分带 $r$ 因子，就是一个典型场景。

`fepg/formula/fbc/heatbc.rz.nml`，**逐字引用**：

```nml
formula heatbc: boundary
  coor(x, source = local)
  coordinate(r, z, source = parent)
  unknown(u)
  material(eh = 1.0e-6, ef = 4.0e-4)

  mass = 0.0
  stif = eh * r * [u; u]
  load = ef * r * [u]
end
```

两条声明，两种来源，缺一不可：

| 声明                                  | 含义                              |
| ----------------------------------- | ------------------------------- |
| `coor(x, source = local)`           | 边界积分域**自身**的参数坐标 `x`。决定局部核的坐标维数 |
| `coordinate(r, z, source = parent)` | 该边界所属**父单元**的物理坐标 `r, z`        |

`source = parent` 是在局部参数坐标之上的**追加**声明，不取代局部参数坐标。两个 `r` 都要：一个定义"在哪积分"，一个提供"积分里的几何量"。

于是 `stif = eh * r * [u; u]` 里的 `r` 是父单元的径向物理坐标——$r$ 因子进入边界积分，与 §4.2 轴对称积分元的 $r$ 出自同一个道理。

> **迁移提醒**：legacy FEPG 里这类几何坐标常被写成 `coef(gx, gy)`。那是错的——`coef` 的语义是"节点量的插值"，几何坐标不是节点量。迁移时直接删除 `coef(gx, gy)`，改用 `coordinate(r, z, source = parent)`。

### 5.6 边界集合从哪来 {#spec-5-6-边界集合从哪来}

边界公式只说"边界上的弱形式是什么"，**不说"哪一段边界"**。

边界集合来自 `bc` 逻辑域，在运行时读入；后端前处理把它映射成具体的边界单元集合。NML 核心语言**没有** `on gamma_hot` 这类语法——边界集合的命名与绑定是后端专用规范的事，不是语言层的事。

本质边界的施加方式由 model 属性控制：

```nml
  essential = eliminate
```

`eliminate` 表示消元法（把约束自由度从系统中消去）。它与边界公式正交：`essential` 管"约束怎么进代数系统"，边界公式管"边界上的弱形式项是什么"。

---

## 第 6 章　时间相关：抛物型方程 {#spec-第-6-章-时间相关-抛物型方程}

### 6.1 从稳态到瞬态 {#spec-6-1-从稳态到瞬态}

瞬态热传导方程：

$\rho c\frac{\partial u}{\partial t} - \nabla\cdot(k\nabla u) = q$

空间离散之后、时间离散之前，得到**半离散**系统：

$M\dot{U} + K U = F$

其中 $M_{ij} = \int \rho c\,\varphi_i\varphi_j$，$K_{ij} = \int k\nabla\varphi_i\cdot\nabla\varphi_j$，$F_i = \int q\,\varphi_i$。

**这三个矩阵正好就是 `mass` / `stif` / `load` 三个贡献槽。** 稳态问题只用 $K$ 和 $F$，瞬态问题三个都要。

### 6.2 完整程序：只换算法 {#spec-6-2-完整程序-只换算法}

`fepg/models/heatd.nml`，**逐字引用**：

```nml
model heatd
  coor = xy
  elem = q4
  field
    #a parb
      heat
      heatfbc
    end  
  end

  workflow 
    bft
    imp(#a)
  end
end 
```

与 §2.2 的 `heat.nml` 对比：

|     | `heat.nml`（稳态）  | `heatd.nml`（瞬态）    |
| --- | --------------- | ------------------ |
| 公式  | `heat` + `hfbc` | `heat` + `heatfbc` |
| 算法  | `ell`           | `parb`             |
| 工作流 | `imp(#a)`       | `bft` + `imp(#a)`  |

**公式 `heat` 一个字没改。** 这就是 §1.2 说的分层收益：瞬态与稳态的差别不在弱形式，而在代数系统与时间推进。

### 6.3 后向欧拉：`parb` {#spec-6-3-后向欧拉-parb}

`fepg/algorithm/parb.nml`，**逐字引用**：

```nml
// algorithm parb — legacy: sch/parb.sch
// Parabolic backward Euler with lumped mass: (M + S*dt) U(n+1) = M*U(n) + F*dt.
algorithm parb
  runtime(dt)
  lumped = true
  initial(U)
  S::ten(2)
  M::ten(2)
  F::ten(1)
  U::ten(1)

  equation
    read(unod, U)
    matrix = [S]*dt + [M]
    force = [F]*dt + [M]*[U]
  end

  solution U
    write(unod, U)
  end
end
```

对照代数推导。对 $M\dot U + KU = F$ 用后向欧拉（$\dot U^{n+1} \approx (U^{n+1}-U^n)/\Delta t$）：

$\left(M + K\Delta t\right)U^{n+1} = M U^n + F\Delta t$

代码是这一步的直译：

| NML                        | 数学                  |
| -------------------------- | ------------------- |
| `read(unod, U)`            | 读入上一时刻的 $U^n$       |
| `matrix = [S]*dt + [M]`    | $K\Delta t + M$     |
| `force = [F]*dt + [M]*[U]` | $F\Delta t + M U^n$ |
| `solution U`               | 解出 $U^{n+1}$        |
| `write(unod, U)`           | 写回计算场状态              |

`[S]`、`[M]`、`[F]` 是**装配后的离散张量**——注意这与公式里的 `[a; b]` 形态不同：方括号里是单个字母，表示"这个贡献槽装配出来的矩阵/向量"，而不是弱形式配对。

`S::ten(2)`、`M::ten(2)`、`F::ten(1)` 是张量声明：二阶张量（矩阵）、一阶张量（向量）。

### 6.4 时间推进：`bft` {#spec-6-4-时间推进-bft}

`fepg/workflow/bft.nml`，**逐字引用**：

```nml
// workflow bft — legacy: epg/bft.f90 / epg/bft.epg
// Time-step controller.
// Runtime binding decides where tmax/dt come from, e.g. GiD <case>.prb,
// legacy time0, or another target-specific system parameter source.
workflow bft
  runtime(time, dt, tmax)
  if it == 0
    read(sys, tmax, dt)
  end

  time = time + dt
  it = it + 1

  if time < tmax
    nstop = 0
  else
    nstop = 1
  end
end
```


`bft`（before time）做三件事：

1. 首次调用时从 `sys` 域读入终止时间 `tmax` 与步长 `dt`
2. 推进时间：`time = time + dt`，步计数 `it` 加一
3. 设置停机标志 `nstop`

它**不求解**，只管时间。求解由 `imp(#a)` 完成。所以 `heatd.nml` 的 workflow 是两句：

```nml
  workflow 
    bft
    imp(#a)
  end
```

外层驱动程序反复执行这个 workflow，直到 `nstop == 1`。

注意 `runtime(time, dt, tmax)`：`dt` 在 `workflow` 里**可写**，在 `formula` / `algorithm` 里**只读**。只有 workflow 能改时间步。

### 6.5 集中质量 {#spec-6-5-集中质量}

`parb` 里有一行 `lumped = true`。

质量矩阵有两种选择：

|                  | 含义            | 后果                 |
| ---------------- | ------------- | ------------------ |
| `lumped = true`  | 一致质量矩阵按行求和成对角 | 显式格式可免解方程组；时间精度略降  |
| `lumped = false` | 一致质量矩阵        | 精度高；每步要解含 $M$ 的方程组 |

这不是"可省略的实现细节"——**两种取值给出不同的离散结果**。选哪个由算法声明，不在公式里。

`parb` 用集中质量是合理的：后向欧拉本来就要解方程组，集中质量省不掉求解，只降精度……但注意 `parb` 的注释明确写了 `with lumped mass`，这是它的既定语义。若不要集中，算法资源里改这一行即可，**公式不动**。

### 6.6 Crank-Nicolson：`par` {#spec-6-6-crank-nicolson-par}

换时间格式同样只换算法。`fepg/algorithm/par.nml`，**逐字引用**：

```nml
// algorithm par — legacy: sch/par.sch
// 抛物型 (Crank-Nicolson): (M + S*dt/2)*U(n+1) = M*U(n) - S*U(n)*dt/2 + F*dt
algorithm par
  runtime(dt)
  lumped = true
  initial(U)
  S::ten(2)
  M::ten(2)
  F::ten(1)
  U::ten(1)

  equation
    read(unod, U)
    matrix = [S]*dt/2+[M]
    force = [F]*dt-[S*U]*dt/2+[M*U]
  end

  solution U
    write(unod, U)
  end
end
```

Crank-Nicolson 是二阶精度（后向欧拉是一阶），代价是右端出现 $-K U^n \Delta t/2$ 这一项——所以 `force` 里多了 `-[S*U]*dt/2`。

`parb` 与 `par` 的差异**全部在 `equation` 块的两行里**。公式、工作流、model 结构都不变。

### 6.7 显式与隐式 {#spec-6-7-显式与隐式}

|        | 隐式                         | 显式                 |
| ------ | -------------------------- | ------------------ |
| 算法     | `parb` / `par` / `newmark` | `exp`              |
| 每步工作   | 解线性方程组                     | 只做矩阵-向量乘           |
| 步长限制   | 无条件稳定（后向欧拉、CN）             | 受 CFL 条件约束         |
| NML 表达 | `matrix = ...` + 求解        | `W = S^{-1}F`，增量更新 |

显式更新的语义见 `fepg/algorithm/exp.nml`（第 18 章详述）：`solution W` 里解出增量 `W`，然后 `u = u + W` 写回**另一个计算场**的状态。这就是为什么 CBS 模板里显式场要带 `#state` 端口。

---

## 第 7 章　向量场与多未知量：线弹性与应力恢复 {#spec-第-7-章-向量场与多未知量-线弹性与应力恢复}

### 7.1 物理问题：线弹性力学的三组方程 {#spec-7-1-物理问题-线弹性力学的三组方程}

弹性体在载荷下的响应由三组方程描述：

|        | 方程                                               | 含义            |
| ------ | ------------------------------------------------ | ------------- |
| **平衡** | $\sigma_{ij,j} + f_i = 0$                        | 力的平衡          |
| **几何** | $\varepsilon_{ij} = \tfrac12(u_{i,j} + u_{j,i})$ | 应变-位移关系       |
| **本构** | $\sigma_{ij} = D_{ijkl}\varepsilon_{kl}$         | 应力-应变关系（胡克定律） |

二维平面应变下，本构矩阵写成

$D = \frac{E}{(1+\nu)(1-2\nu)}\begin{bmatrix}1-\nu & \nu & 0\\ \nu & 1-\nu & 0\\ 0 & 0 & \tfrac{1-2\nu}{2}\cdot 2\end{bmatrix}$

弱形式：对任意虚位移 $\mathbf{w}$，

$\int_\Omega \boldsymbol{\sigma} : \delta\boldsymbol{\varepsilon}\,d\Omega = \int_\Omega \mathbf{f}\cdot\mathbf{w}\,d\Omega + \int_{\partial\Omega}\mathbf{t}\cdot\mathbf{w}\,d\Gamma$

### 7.2 位移方程 `del` {#spec-7-2-位移方程-del}

`fepg/formula/solid/elastic/del.xy.nml`，**逐字引用**（省略文件头注释）：

```nml
formula del
  coor(x, y)
  unknown(u, v)
  material(pe = 1.0e10, pv = 0.3, fu = 0.0, fv = 0.0, rou = 0.0, alpha = 0.0)

  // 体积因子。legacy `@l vol.xy n`
  vol = vol.xy()
  exx = u/x
  eyy = v/y
  exy = u/y + v/x
  fact = pe/(1.0+pv)/(1.0-pv*2.0)*vol
  shear = (0.5-pv)

  mass = rou*vol
  damp = rou*alpha*vol
  stif = fact*((1.0-pv)*[exx;exx] + pv*[exx;eyy] + pv*[eyy;exx] + (1.0-pv)*[eyy;eyy]) + shear*fact*[exy;exy]
  load = [u]*fu*vol + [v]*fv*vol
end
```

对照 §7.1：

| NML                              | 数学                                                                      |
| -------------------------------- | ----------------------------------------------------------------------- |
| `unknown(u, v)`                  | 位移矢量 $\mathbf{u} = (u, v)$，两个未知量                                        |
| `exx = u/x`                      | $\varepsilon_{xx} = \partial u/\partial x$                              |
| `eyy = v/y`                      | $\varepsilon_{yy} = \partial v/\partial y$                              |
| `exy = u/y + v/x`                | 工程剪应变 $\gamma_{xy} = \partial u/\partial y + \partial v/\partial x$     |
| `fact = pe/(1+pv)/(1-2*pv)*vol`  | $\dfrac{E}{(1+\nu)(1-2\nu)}\,d\Omega$                                   |
| `shear = 0.5-pv`                 | 使 `shear*fact` = $G = \dfrac{E}{2(1+\nu)}$                              |
| `stif = ...`                     | $\int\boldsymbol{\sigma}:\delta\boldsymbol{\varepsilon}\,d\Omega$ 的逐项展开 |
| `load = [u]*fu*vol + [v]*fv*vol` | $\int (f_x w_x + f_y w_y)\,d\Omega$                                     |

`stif` 一行就是本构矩阵的直译：四项域积分贡献（$D_{11}\varepsilon_{xx}\delta\varepsilon_{xx}$、$D_{12}\varepsilon_{xx}\delta\varepsilon_{yy}$、$D_{21}\varepsilon_{yy}\delta\varepsilon_{xx}$、$D_{22}\varepsilon_{yy}\delta\varepsilon_{yy}$）加一项剪切贡献（$G\gamma_{xy}\delta\gamma_{xy}$）。

**先给应变分量起名、再用名字装配**，是让这一行可读的关键。若把导数直接写进配对，这一行会变成四倍长的天书。

> **为什么笛卡尔公式里的 `vol` 看起来可有可无。** `vol.xy()` 恒为 `1.0`（第 4 章）。所以 `del.xy` 里 `fact` 带不带 `vol`，在笛卡尔坐标下数值完全一样。它的作用是**让同一份弱形式换到 `rz` / `rs` 坐标系时自动带上正确的测度因子**。写 NML 时习惯性地在每个双线性形式上乘 `vol`，是保持公式坐标无关的正确做法。

### 7.3 完整程序：位移场 + 应力场 {#spec-7-3-完整程序-位移场-应力场}

`fepg/models/el.nml`，**逐字引用**：

```nml
model el
  coor = xy
  elem = q4
  field
    #a ell
      del
      stres
    end  
    #b str
      sel(#mechanical = #a)
    end
  end
  workflow
    imp(#a)
    str(#b, #a)
  end
end
```

**两个计算场**：

- `#a` 用 `ell` 算法，装配 `del`（域）+ `stres`（边界面力）→ 解出位移
- `#b` 用 `str` 算法，装配 `sel`（应力恢复）→ 由位移算出应力

`#b` 的公式 `sel` 带端口 `#mechanical`，绑定到 `#a`。这就是**计算场间的依赖**：`sel` 要读 `#a` 的位移。

### 7.4 为什么要单独一个应力场 {#spec-7-4-为什么要单独一个应力场}

有限元求出的是**位移**，应力要后处理得到。朴素做法是在单元内直接算 $\sigma = D\varepsilon(u)$——但那样得到的应力在单元间不连续、精度比位移低一阶。

**应力恢复**（stress recovery）的做法是：把应力当作**新的未知量**，用 $L^2$ 投影求它。

$\int_\Omega \sigma_h\,\delta\sigma\,d\Omega = \int_\Omega D\varepsilon(u_h)\,\delta\sigma\,d\Omega$

左边是质量矩阵，右边是载荷。这正是 `sel` 的形状。

`fepg/formula/solid/elastic/sel.xy.nml`，**逐字引用**（省略文件头注释）：

```nml
formula sel(#mechanical(u, v))
  coor(x, y)
  unknown(dxx, dyy, dxy)
  material(pe = 1.0e10, pv = 0.3)

  // 体积因子。legacy `@l vol.xy n`
  vol = vol.xy()
  fact = pe/(1.0+pv)/(1.0-2.0*pv)
  shear = (1.0-2.0*pv)/2.0
  e = gradv.xy(u, v)
  exx = e[1, 1]
  eyy = e[2, 2]
  exy = e[1, 2] + e[2, 1]
  fxx = fact*(1.0-pv)*exx*vol + fact*pv*eyy*vol
  fyy = fact*pv*exx*vol + fact*(1.0-pv)*eyy*vol
  fxy = fact*shear*exy*vol

  mass = vol
  stif = 0.0*[dxx;dxx]
  load = [dxx]*fxx*vol + [dyy]*fyy*vol + [dxy]*fxy*vol
end
```

读法：

| NML                              | 含义                             |
| -------------------------------- | ------------------------------ |
| `formula sel(#mechanical(u, v))` | 声明端口 `#mechanical`，提供变量 `u, v` |
| `unknown(dxx, dyy, dxy)`         | 应力分量是**本场的未知量**                |
| `e = gradv.xy(u, v)`             | 调用库函数求位移梯度，返回 2×2 张量           |
| `exx = e[1, 1]`                  | **方括号索引**，取张量分量                |
| `fxx / fyy / fxy`                | $D\varepsilon$ 的三个分量，即待投影的量    |
| `mass = vol`                     | $L^2$ 投影的度量矩阵                  |
| `stif = 0.0*[dxx;dxx]`           | 投影问题无刚度项                       |
| `load = [dxx]*fxx*vol + ...`     | 投影的右端                          |

三个要点：

**一、端口提供变量，不是采样。** `#mechanical(u, v)` 里的 `u, v` 是**该端口提供的外部只读变量**，在公式体里当作已知场直接使用——可以对它求偏导（`gradv.xy(u, v)`）。不需要、也不应该再写 `sample(...)` 或 `coef(...)`。

**二、`str` 算法是 $W = S^{-1}F$ 的一步直接解。** `fepg/algorithm/str.nml`，逐字引用：

```nml
// algorithm str — legacy: sch/str.sch
// 应力恢复派生场: W = S^{-1} F
// 被 solve(str, #field, #dep) 调用 → lower 到 SOLVstr
// @nbde: ntype = nbdetype — 边界单元类型,由 boundary 系统处理
algorithm str
  lumped = true
  domain = boundary
  S::ten(2)
  M::ten(2)
  F::ten(1)

  equation
    matrix = [S]
    mass = [M]
    force = [F]
  end

  solution W
    write(unod, W)
  end
end
```

注意 `equation` 里同时有 `matrix = [S]` 和 `mass = [M]`——投影用的是**质量矩阵**作系统矩阵，`stif` 贡献槽的零刚度不参与。`lumped = true` 让这个"解"退化成一次除法。

**三、调度顺序由 workflow 给出。** `fepg/workflow/str.nml`，逐字引用：

```nml
// workflow str — legacy: maclib #str
// 应力恢复: SOLVstr a %1
// legacy a 是目标恢复场, %1 是依赖源场.
workflow str(#target, #dep)
  solve(#target, method = str, dep = #dep)
end
```

`el.nml` 里 `str(#b, #a)`：`#b` 是目标场，`#a` 是依赖源。`method = str` 指定用 `str` 算法，`dep = #dep` 建立调度依赖——必须先解完 `#a` 才能解 `#b`。

### 7.5 三维 {#spec-7-5-三维}

`fepg/formula/solid/elastic/del.xyz.nml` 与 `sel.xyz.nml` 是同样的结构，只是未知量变成 `(u, v, w)`、应变分量变成六个。位移公式仍是 `ell`，应力恢复仍是 `str`，model 结构不变——**换维度只换公式与 `coor`，不改架构**。

---

## 第 8 章　结构动力学：波动与 Newmark {#spec-第-8-章-结构动力学-波动与-newmark}

### 8.1 物理问题 {#spec-8-1-物理问题}

弹性体在动载荷下：

$\rho\ddot{\mathbf{u}} + \rho\alpha\dot{\mathbf{u}} - \nabla\cdot\boldsymbol{\sigma} = \mathbf{f}$

半离散后：

$M\ddot{U} + C\dot{U} + K U = F$

与 §6.1 的抛物型方程相比多了一个二阶导数项。这一次 **`mass` / `damp` / `stif` 三个贡献槽全部上场**——`del.xy` 里那两行 `mass = rou*vol`、`damp = rou*alpha*vol` 就是为这一章准备的。

### 8.2 Newmark-β 法 {#spec-8-2-newmark-β-法}

Newmark 是最常用的隐式时间积分。它假设在 $[t_n, t_{n+1}]$ 内：

$U^{n+1} = U^n + \Delta t\,\dot U^n + \Delta t^2\left[\left(\tfrac12-\beta\right)\ddot U^n + \beta\,\ddot U^{n+1}\right]$  
$$\dot U^{n+1} = \dot U^n + \Delta t\left[(1-\gamma)\ddot U^n + \gamma,\ddot U^{n+1}\right]$

代入运动方程，得到只含 $U^{n+1}$ 的方程组。八个系数 $a_0 \ldots a_7$ 是 $\beta$、$\gamma$、$\Delta t$ 的组合。

### 8.3 `newmark` 算法 {#spec-8-3-newmark-算法}

`fepg/algorithm/newmark.nml`，**逐字引用**：

```nml
// algorithm newmark - legacy: sch/newmark.sch
// Newmark-β 时间积分: M*U,tt + C*U,t = LU + F
// precompute 段一次性计算 Newmark 系数 a0-a7，equation/solution 共享。
algorithm newmark
  runtime(dt)
  lumped = true
  initial(U1, V1, W1)
  S::ten(2)
  M::ten(2)
  C::ten(2)
  F::ten(1)
  V::ten(1)
  W::ten(1)
  U1::ten(1)
  V1::ten(1)
  W1::ten(1)

  precompute
    o = 0.5
    aa = 0.25*(0.5 + o)*(0.5 + o)
    a0 = 1.0/(dt*dt*aa)
    a1 = o/(aa*dt)
    a2 = 1.0/(aa*dt)
    a3 = 1.0/(2*aa) - 1.0
    a4 = o/aa - 1.0
    a5 = dt/2*(o/aa - 2.0)
    a6 = dt*(1.0 - o)
    a7 = dt*o
  end

  equation
    read(unod, U1, V1, W1)
    matrix = [S] + [M]*a0 + [C]*a1
    force = [F] + [M*U1]*a0 + [M*V1]*a2 + [M]*[W1]*a3 + [C*U1]*a1 + [C]*[V1]*a4 + [C]*[W1]*a5
  end

  solution U
    read(unod, U1, V1, W1)
    W = (U - U1)*a0 - V1*a2 - W1*a3
    V = V1 + W*a7 + W1*a6
    write(unod, U, V, W)
  end
end
```

结构很清楚：

| 块            | 作用                                                |
| ------------ | ------------------------------------------------- |
| `precompute` | 算 $a_0 \ldots a_7$。每次 `solve` 调用重算一次（非线性的每轮迭代都重算） |
| `equation`   | 装配有效刚度矩阵与有效载荷                                     |
| `solution U` | 解出位移，再回代速度 `V`、加速度 `W`，写回状态                       |

`matrix = [S] + [M]*a0 + [C]*a1`　就是有效刚度 $K + a_0 M + a_1 C$。

`initial(U1, V1, W1)` 声明需要初始化的三个状态量——位移、速度、加速度。它们通过 `read(unod, U1, V1, W1)` / `write(unod, U, V, W)` 在 `unod` 域里跨时间步持久保存。

### 8.4 完整程序：动载荷与波动 {#spec-8-4-完整程序-动载荷与波动}

三个模板共用同一套公式，只换算法：

| 模板                          | 算法        | 物理               |
| --------------------------- | --------- | ---------------- |
| `models/newmark.nml` | `newmark` | Newmark-β 隐式积分   |
| `models/wave.nml`    | `wave`    | 波动方程             |
| `models/eld.nml`     | `waveUr`  | Newmark 的位移-速度形式 |

`fepg/models/newmark.nml`，**逐字引用**：

```nml
model newmark
  coor = xy
  elem = q4
  field
    #a newmark
      del
      stres
    end  
    #b str
      sel(#mechanical = #a)
    end
  end
  workflow
    bft
    imp(#a)
    str(#b, #a)
  end
end
```

与 §7.3 的 `el.nml` 对比：**公式、单元、计算场结构、应力恢复全部不变**，只有三处差异：

1. 算法 `ell` → `newmark`
2. workflow 多了 `bft`（时间推进）
3. 算法从"解一次"变成"每个时间步解一次"

这就是分层的全部意义。

### 8.5 `waveUr`：Newmark 的另一种整理 {#spec-8-5-waveur-newmark-的另一种整理}

`fepg/algorithm/waveUr.nml`，**逐字引用**：

```nml
// algorithm waveUr — legacy: sch/waveUr.sch
// 波动方程 (Newmark-β): M*U,tt + C*U,t = LU + F, C = b1*M - b2*L
// b1/b2 是 Newmark 参数, 默认 0.5
algorithm waveUr(b1 = 0.5, b2 = 0.5)
  runtime(dt)
  initial(U1, V1)  
  lumped = true
  S::ten(2)
  M::ten(2)
  C::ten(2)
  F::ten(1)
  U1::ten(1)
  V1::ten(1)

  equation
    read(unod, U1, V1)
    matrix = [S]*(b2+dt)*dt+[M]*(1+b1*dt)
    force = [F]*dt*dt+[M*U1]*(1+b1*dt)+[M*V1]*dt+[S*U1]*b2*dt
  end

  solution U
    read(unod, U1, V1)
    V1 = U - U1
    V1 = V1/dt
    U1 = U
    write(unod, U1, V1)
  end
end
```

两个看点：


**一、算法可以带参数。** `algorithm waveUr(b1 = 0.5, b2 = 0.5)`——Newmark 参数在算法头声明并给默认值。调用处可覆盖。

**二、只存 $(U, V)$ 不存加速度。** 阻尼取 $C = b_1 M - b_2 K$ 的形式后，加速度可以从位移差分回代（`V1 = (U - U1)/dt`）。这是同一数学的不同代数整理，状态量少一个。

---

## 第 9 章　非线性：材料、几何、边界 {#spec-第-9-章-非线性-材料-几何-边界}

### 9.1 三类非线性 {#spec-9-1-三类非线性}

| 类型        | 来源                 | NML 表达手段               |
| --------- | ------------------ | ---------------------- |
| **材料非线性** | 本构关系依赖解（弹塑性、渗流、损伤） | 材料历史 `mhs`、条件分支、外部本构过程 |
| **几何非线性** | 应变-位移关系非线性（大变形）    | 位移梯度采样 `sample`、张量运算   |
| **边界非线性** | 边界条件依赖解（接触、自由面）    | 边界公式内的条件分支             |

三类都要**迭代求解**，因此在 model 层表现为：算法换成非线性版本、工作流换成迭代版本。

### 9.2 边界非线性：无压渗流的自由面 {#spec-9-2-边界非线性-无压渗流的自由面}

**物理问题。** 土石坝内的渗流，总水头 $u$ 满足达西定律（$u=z+p/\gamma$：$z$ 为位置高程、$p$ 为孔隙水压力、$\gamma$ 为流体容重，见 SG6 无压渗流算例）。自由面以上是干区（不导水），以下是湿区。自由面位置本身未知——这是经典的**自由边界问题**。

FEPG 用**变网格/截断法**处理：在全域求解，但对位于自由面以上的点，把渗透系数置零（并留一点小值保证矩阵非奇异）。

`fepg/formula/dam/dam.xy.nml`，**逐字引用**（省略文件头注释）：

```nml
formula dam
  coor(x, y)
  unknown(u)
  sample(un <- u, layer = iterate)
  material(pk = 1.0, eq = 0.0)

  // 体积因子。legacy `@l vol.xy n`
  vol = vol.xy()
  pk1 = pk
  em = 0.0
  if un < y
    pk1 = 0.0
    em = 1.0e-8
  end

  mass = 0.0
  stif = pk1*vol*[u/x;u/x] + pk1*vol*[u/y;u/y] + em*[u;u]
  load = eq*vol*[u]
end
```

**数学读法。** 弱形式是 $\int k\nabla u\cdot\nabla w\,d\Omega$，但这里的 $k$ 不是常数：

$$
k_{\text{eff}} = \begin{cases} k, & u \geq y \quad(\text{湿区})\\ 0, & u < y \quad(\text{干区，加小量 } \varepsilon) \end{cases}
$$

判据 `un < y` 是"该点水头低于其高程"——即位于自由面以上。这是**边界非线性**：边界位置由解决定。

三个技术点：

**一、`sample` 与 `layer`。**

```nml
  sample(un <- u, layer = iterate)
```

`un` 是**当前场在求积点上的离散采样**——不是材料参数、不是坐标。`u` 是节点未知量，`un` 是它插值到求积点的值。没有这一步，公式里无法在求积点上判断"这个点湿不湿"。

`layer` 三种语义不得互换：

|             | 含义                      |
| ----------- | ----------------------- |
| `iterate`   | 当前非线性迭代的场值；每轮迭代可更新      |
| `previous`  | 当前时间步 / 求解调用开始前保留的上一层场值 |
| `committed` | 最近一次收敛并接受的场值            |

涉及非线性或历史相关计算的形式应**显式写出** `layer`，不要依赖后端默认值。

**二、条件分支在公式里是合法的，但有约束。** 公式里的 `if` 作用于**求积点上的标量判断**，不能包含外部过程调用或嵌套 `if`（后端限制）。

**三、`em*[u;u]` 是正则化。** 干区刚度置零会让矩阵奇异，加 $\varepsilon = 10^{-8}$ 保证可解。

### 9.3 非线性求解：算法与工作流 {#spec-9-3-非线性求解-算法与工作流}

`fepg/models/damfb.nml`，**逐字引用**：

```nml
model damfb
  coor = xy
  elem = q4
  field
    #a nell
      dam
      // damfbc
    end
    #b str
      gra(#damage = #a)
    end
  end
  workflow
    nimp(#a)
    str(#b, #a)
  end
end
```

算法 `nell` 是非线性椭圆求解，工作流 `nimp` 是迭代版隐式。`fepg/workflow/nimp.nml`，逐字引用：

```nml
// workflow nimp — legacy: maclib #nimp
// 非线性隐式迭代: START a / itn=1 / itnmax=50 / nend=0 / do while(nend==0) SOLVc a
workflow nimp(#a)
  start(#a)
  itn = 1
  itnmax = 50
  nend = 0
  while nend == 0
    solve(#a)
  end
end
```

`nend` 是收敛标志，由算法在 `solution` 段里设置（收敛则 `nend = 1`）。`nimp` 只管"反复求解直到收敛"，收敛判据在算法里。这是**判据归算法、循环归工作流**的分工。

配套的 `gra` 是一个**孔隙水压力导出场**：把总水头 $u$ 换算成 $p=\gamma\,(u-y)$，自由面以上（$u<y$）置零，再用集中质量投影输出节点值。`fepg/formula/dam/gra.xy.nml`，逐字引用（省略文件头）：

```nml
formula gra(#damage(u))
  coor(x, y)
  unknown(p)
  material(gama = 1.0)

  f = (u - y)*gama
  if f < 0.0
    f = 0.0
  else
    f = u
  end

  mass = 1.0
  stif = 0.0*[p;p]
  load = f*[p]
end
```

同样是零刚度 + 纯载荷的投影结构，与 §7.4 的应力恢复同形。

**一处语料存疑（逐字引用，不作修正）**：`else` 分支写的是 `f = u`（总水头）而非保留 $\gamma(u-y)$，与 `f` 的初始定义不一致；其意图无文档依据——可能是笔误，也可能是有意输出「干区置零的水头场」以便绘制自由面。

### 9.4 几何非线性：有限变形 {#spec-9-4-几何非线性-有限变形}

**物理问题。** 大变形下，应变-位移关系不再是线性的。用 Green-Lagrange 应变：

$E_{ij} = \tfrac12(u_{i,j} + u_{j,i} + u_{k,i}u_{k,j})$

第三项是位移梯度的**二次项**——这就是几何非线性的来源。

`fepg/formula/solid/fini/dfini.xy.nml` 的文件头注释把推导写得极其清楚，**逐字引用**：

```nml
// 数学推导(照抄 legacy 文件头,它写得比任何转述都清楚):
//
//   sij,j + fi = 0
//   e = el(u) + en(u,u),其中
//     el(u)   = (ui,j + uj,i)*aij      (线性部分)
//     en(u,v) = uk,i * vk,j * aij      (二次部分)
//
//   对 e 线性化(u = un + du,un 是上一迭代步位移):
//     e(u) = el(u) + en(u,un) + en(un,u) - en(un,un)
//     de   = el(du) + en(du,un) + en(un,du)
//
//   弱形式:(d*l(u), l(du)) = (d*enn, l(du)) + (f, du)
//     l(v) = el(v) + en(v,un) + en(un,v)
//     enn  = en(un,un)                  <- 上一步的二次项,进载荷
```

公式体，**逐字引用**（省略注释）：

```nml
formula dfini
  coor(x, y)
  unknown(u, v)
  // un/vn 是上一迭代步位移(节点值,需形函数插值)
  sample(un <- u, vn <- v, layer = iterate)
  material(pe = 1.0e10, pv = 0.3, fu = 0.0, fv = 0.0, rou = 0.0, alpha = 0.0)

  vol = vol.xy()
  fact = pe/(1.0+pv)/(1.0-2.0*pv)*vol
  shear = (0.5-pv)
  sm = ten((1.0-pv, pv), (pv, 1.0-pv))
  en = gradv.xy(un, vn)
  enn = transpose(en)*en
  env = ten(enn[1,1], enn[2,2])
  denv = (sm*env)/2.0
  fg = ten((1.0 + en[1,1], en[1,2]), (en[2,1], 1.0 + en[2,2]))

  exx = u/x*fg[1,1] + v/x*fg[2,1]
  eyy = u/y*fg[1,2] + v/y*fg[2,2]
  exy = u/y*fg[1,1] + v/x*fg[2,2] + u/x*fg[1,2] + v/y*fg[2,1]
  ev = ten(exx, eyy)
  smev = sm*ev

  mass(u, v) = rou*vol
  damp(u, v) = rou*alpha*vol

  stif = fact*[ev; smev] + shear*fact*[exy; exy]
  load = [u]*fu*vol + [v]*fv*vol + fact*[ev; denv] + [exy]*enn[1,2]*shear*fact
end
```

关键在 `fg`——**变形梯度** $F = I + \nabla u^n$。线性化后的应变算子每一项都是"位移偏导 × $F$ 的分量"，于是刚度项仍是 $[ev; smev]$ 这种标准双线性形式，**只是系数带了 $F$**。这就是 Newton 线性化的本质：非线性问题被拆成一串线性问题，每步的刚度矩阵用上一步的变形状态修正。

`fg` 的构造细节，文件头注释说得很清楚，**逐字引用**：

```nml
// 展开后(fl_ij = ∂(du_i)/∂x_j 是 trial 函数梯度,en_ij = ∂un_i/∂x_j):
//   exx = u/x + (u/x)*en(1,1) + (v/x)*en(2,1)
//   eyy = v/y + (u/y)*en(1,2) + (v/y)*en(2,2)
//   exy = u/y + v/x + (u/x)*en(1,2) + (v/x)*en(2,2)
//                   + (u/y)*en(1,1) + (v/y)*en(2,1)
//
// 按 `1 + en_ii` 归并同类项,三式都变成「位移偏导 × F 的元素」之和:
//   exx = u/x*fg(1,1) + v/x*fg(2,1)
//   eyy = u/y*fg(1,2) + v/y*fg(2,2)
//   exy = u/y*fg(1,1) + v/x*fg(2,2) + u/x*fg(1,2) + v/y*fg(2,1)
```

### 9.5 材料非线性：弹塑性 {#spec-9-5-材料非线性-弹塑性}

**物理问题。** 应力超过屈服面后产生塑性变形，本构变成**路径相关**——当前应力不仅取决于当前应变，还取决于整个加载历史。

这带来一个新的需求：**材料历史必须在求积点上保存**。

完整程序 `fepg/models/ep.nml`，**逐字引用**：

```nml
model ep
  coor = xy
  elem = q4
  quad = g2
  field
    #a ellp
      dep
      stres
    end  
    #b str
      sep(#mechanical = #a)
    end
  end
  workflow
    bft
    nimp(#a)
    str(#b, #a)
  end
end
```

三个要素：非线性算法 `ellp`、时间推进 `bft`、迭代工作流 `nimp`。

塑性本构的实现细节见第 10 章的 `mhs` 部分。

### 9.6 迭代控制：步长自适应 {#spec-9-6-迭代控制-步长自适应}

非线性迭代不总是收敛。`fepg/algorithm/ellp.nml` 实现了带步长控制的自适应迭代，**逐字引用**其核心逻辑：

```nml
algorithm ellp
  runtime(time, dt)
  initial(u1)
  coef(u1)
  S::ten(2)
  M::ten(2)
  F::ten(1)
  u1::ten(1)               // 前一迭代解
  ue::ten(1)               // 增量
  du::ten(1)               // 前一迭代增量
  gu::ten(1)               // 累积总位移

  equation
    read(unod, u1, du, gu)
    matrix = [S]
    force = [F] + [S*u1]
  end

  solution u
    read(unod, u1, du, gu)
    ue = u - u1
    if itn == 1
      cc::state = 1.0
    end
    if itn > 1
      aa = [ue; ue]
      ab = [ue; du]
      bb = [du; du]
      rab = sqrt(aa) * sqrt(bb)
      if ab > 0.5*rab
        cc = cc * 2.0
      end
      ...
      if ab < -0.80*rab
        cc = cc * 0.5
      end
    end
    if cc > 1.0
      cc = 1.0
    end
    err = [ue; ue]
    ue = ue * cc
    u1 = u1 + ue
    ul = [u1; u1]

    if err < 1.0e-8 || err < 1.0e-8*ul || itn > itnmax
      nend = 1
      if time < 1.5*dt
        gu = 0.0
      end
      gu = gu + u1
      itn = 1
      du = 0.0
    else
      du = ue
      itn = itn + 1
    end
    write(unod, u1, du, gu)
  end
end
```

机制：用本次增量 `ue` 与上次增量 `du` 的内积比（`aa`、`ab`、`bb`）判断迭代是在"稳步推进"还是"来回震荡"，据此放大或缩小松弛系数 `cc`。收敛后累加总位移 `gu`。

注意 `cc::state = 1.0`——`::state` 声明跨调用持久的标量（第 10 章）。`itn`、`cc` 都必须在迭代之间保持，否则这个算法不成立。

---

## 第 10 章　状态与历史：`unod`、`mhs`、`::state` {#spec-第-10-章-状态与历史-unod-mhs-state}

### 10.1 三种持久性，三个层次 {#spec-10-1-三种持久性-三个层次}

有限元程序要"记住"三种不同生命周期的东西。NML 用三套机制表达它们，层次分明：

| 机制        | 记什么               | 生命周期           | 声明位置                       |
| --------- | ----------------- | -------------- | -------------------------- |
| `unod`    | 计算场的节点解            | 跨时间步 / 跨迭代，计算场级 | `algorithm` 的 `read/write` |
| `mhs`     | 求积点上的材料状态         | 跨时间步，单元 × 求积点  | `formula` 的 `read/write`   |
| `::state` | 算法内的标量（迭代计数、松弛系数） | 跨调用，算法级        | `algorithm` 内声明            |

三者的共同点：**都不访问文件系统**。它们是抽象的逻辑域，具体存储形态由后端决定。

### 10.2 `unod`：计算场持久状态 {#spec-10-2-unod-计算场持久状态}

```nml
read(unod, U1, V1, W1)
write(unod, U, V, W)
```

裸 `unod` 等价于 `unod(self)`——读写**当前计算场自己**的节点状态。这是时间积分算法的基石：`newmark` 每步读入上一时刻的 $(U^n, \dot U^n, \ddot U^n)$，写回新时刻的 $(U^{n+1}, \dot U^{n+1}, \ddot U^{n+1})$。

跨计算场更新要声明端口。看 `fepg/algorithm/exp.nml`，**逐字引用**：

```nml
// algorithm exp — legacy: sch/exp.sch
// 显式更新: W = S^{-1} F, u += W
// 被 solve(exp, #field, #dep) 调用 → lower 到 STARTexp / SOLVexp
// @nbde: ntype = nbdetype — 边界单元类型,由 boundary 系统处理
algorithm exp(#state)
  lumped = true
  domain = boundary
  S::ten(2)
  M::ten(2)
  F::ten(1)
  u::ten(1)

  equation
    matrix = [S]
    mass = [M]
    force = [F]
  end

  solution W
    read(unod(#state), u)
    u = u + W
    write(unod(#state), u)
  end
end
```

`algorithm exp(#state)` 声明端口 `#state`；`read(unod(#state), u)` / `write(unod(#state), u)` 读写**那个计算场**的状态。model 里绑定：

```nml
  #b exp(#state = #a)
    nscbs(#flow = #a)
  end
```

`#state = #a` 告诉后端：`unod(#state)` 就是 `#a` 的状态缓冲区。这是 CBS 分裂的枢纽——显式步的解要累加回**隐式场**的状态（第 11 章）。

### 10.3 `mhs`：求积点材料历史 {#spec-10-3-mhs-求积点材料历史}

弹塑性本构要记住每个求积点的应力、塑性应变、累计塑性指标。这些量的**个数和含义因本构而异**，所以语言不提供固定的"材料状态"结构，只提供**通道**。

`fepg/formula/solid/ep/sep.xy.nml`（二维弹塑性应力恢复），**逐字引用**关键片段：

```nml
formula sep(#mechanical(un, vn))
  coor(x, y)
  unknown(sxx, syy, sxy, sq, did)
  material(pe = 1.0e10, pv = 0.3, fx = 0.0, fy = 0.0, p1 = 0.2, p2 = 1000.0, p4 = 0.0, qn = 2.0, rho = 3000.0, alpha = 0.6)
  array(dep(1), ds(3), dspv(2), dspp(1), dpv(2), dpp(1), ddf(3), p(4), str(4))

  read(mhs, str)
  vol = vol.xy()
  ...
  str[1] += dsv[1]
  str[2] += dsv[2]
  str[3] += dsp
  ...
  $getyield(p, str, d, shear, a, ddf, kq, emohrc, ialpha)
  ...
  if dln > 0.0
    b = 1.0/a
    eid = -1.0
    ...
    str[1] -= dsv[1] + ddf[1]*prag*b
    str[2] -= dsv[2] + ddf[2]*prag*b
    str[3] -= dsp + ddf[3]*prag*b
  else
    b = 0.0
    eid = 1.0
  end
  ...
  load = [sxx]*str[1]*vol + [syy]*str[2]*vol + [sxy]*str[3]*vol + [sq]*str[4]*vol + [did]*eid*vol
  write(mhs, str)
end
```

三样东西构成全部语义：

1. `array(..., str(4))` —— `str` 是**普通局部工作向量**，与其它变量没有区别
2. `read(mhs, str)` ——拷入：该求积点的材料历史 → `str`
3. `write(mhs, str)` ——拷出：`str` → 该求积点的材料历史

后端从这三样推出**全部**存储事务：

| 后端要生成的   | 从哪推出                          |
| -------- | ----------------------------- |
| 通道宽度 $m$ | `array(str(4))` 声明的形状 → $m=4$ |
| 存储总量     | `nelem × ngaus × m`           |
| 分配与释放    | 长度非生成期常量 → 动态分配，分配时清零         |
| 共享身份     | element 语境 + 通道宽度             |

本例 `str(4)` 存的是：应力三个分量（$s_{xx}, s_{yy}, s_{xy}$）+ 累计塑性指标。第四个分量由 `kq` 选择口径（体积塑性应变 / 等效塑性应变 / 塑性功），见公式里的三个互斥 `if`。

**塑性本构算法本身在外部过程里。** `$getyield(...)`、`$emohrc(...)`、`$invm(...)` 带 `$` 前缀，是外部过程黑盒——NML 不规定它们的实现，后端原样透传调用。这是有意的：屈服判断、本构积分、矩阵求逆都是成熟的数值子程序，写成黑盒比塞进语言里更实际。

**`array` 与 `::state` 不冲突。** `str` 的持久性来自 `mhs` 通道，不来自 `array` 声明；`array` 只声明形状。

### 10.4 `::state`：算法持久控制量 {#spec-10-4-state-算法持久控制量}

```nml
  cc::state = 1.0
```

声明 `cc` 是跨调用持久的标量，对应 Fortran `save` / C `static`。典型用途：迭代计数 `itn`、松弛系数 `cc`、总位移累加 `gu`。

两条约束：

1. **禁止隐式提升**——后端不得把用户未声明 `::state` 的局部变量自动提升为持久变量
2. **存储细节不进语言层**——如果变量只是后端的工作数组或辅助量，不写进 NML

### 10.5 怎么选 {#spec-10-5-怎么选}

| 你要记住的东西       | 用            |
| ------------- | ------------ |
| 一个场在上一时间步的节点值 | `unod`       |
| 每个求积点的本构状态    | `mhs`        |
| 迭代次数、松弛系数     | `::state`    |
| 只是本轮计算的中间量    | 普通局部变量，什么也不用 |

---

---

# 第三部分　复杂应用

## 第 11 章　不可压缩流动：斯托克斯与 CBS 分裂 {#spec-第-11-章-不可压缩流动-斯托克斯与-cbs-分裂}

### 11.1 物理问题：难在哪里 {#spec-11-1-物理问题-难在哪里}


不可压缩 Navier-Stokes 方程：

$\frac{\partial\mathbf{u}}{\partial t} + \mathbf{u}\cdot\nabla\mathbf{u} = -\nabla p + \nu\nabla^2\mathbf{u} + \mathbf{f}, \qquad \nabla\cdot\mathbf{u} = 0$

难在两点：

1. **压力没有时间导数项。** 动量方程里 $\nabla p$ 是源项，但连续性方程 $\nabla\cdot\mathbf{u}=0$ 里没有 $\partial p/\partial t$。系统既不是标准的抛物型也不是椭圆型。
2. **对流项是非线性的** $\mathbf{u}\cdot\nabla\mathbf{u}$。

**CBS（Characteristic-Based Split，基于特征线的分裂）方法**把这两件事拆开：

| 步        | 解什么                                                                          | 特性         |
| -------- | ---------------------------------------------------------------------------- | ---------- |
| ① 黏性/压力步 | $-\nu\nabla^2\mathbf{u} + \nabla p = \mathbf{f}$ 与 $\nabla\cdot\mathbf{u}=0$ | 线性、隐式、大步长  |
| ② 对流步    | 沿特征线推进 $\mathbf{u}\cdot\nabla\mathbf{u}$                                     | 非线性、显式、小步长 |

FEPG 的 `cbs` 模板正是这个结构：**两个计算场，两种算法，一套子步工作流**。

### 11.2 完整程序 {#spec-11-2-完整程序}

`fepg/models/cbs.nml`，**逐字引用**：

```nml
model cbs
  coor = xy
  elem = q4
  field
    #a par
      stokefem 
    end
    #b exp(#state = #a)
      nscbs(#flow = #a)
    end
  end

  workflow
    bft
    cbs(#a, #b)
  end
end
```

读法：

- `#a` 用 `par`（Crank-Nicolson），装配 `stokefem`——黏性/压力步，隐式
- `#b` 用 `exp`（显式），装配 `nscbs`——对流步
- `#b exp(#state = #a)`：显式步的解要**累加回 `#a` 的状态**
- `nscbs(#flow = #a)`：对流步要读 `#a` 的速度场

两个端口 (`#state` / `#flow`) 指向同一个计算场 `#a`，含义不同：一个是"往哪写"，一个是"从哪读"。

### 11.3 黏性/压力步 `stokefem` {#spec-11-3-黏性-压力步-stokefem}

`fepg/formula/ns/splitting/cbs/fem/stokefem.xy.nml`，**逐字引用**（省略注释）：

```nml
formula stokefem
  coor(x, y)
  unknown(u, v, p)
  material(rou = 1.0, emu = 0.1, fx = 0.0, fy = 0.0, penaly = 1.0e3)
  // 压力 p 加 bubble 修饰 -> 形函数行尾追加 `-1./4`
  // 对应 legacy `shap %1 %2r p 1 2 3 4` 的 `r` modifier
  basis(p = bubble)

  vol = vol.xy()

  ux = u/x
  uy = u/y
  vx = v/x
  vy = v/y
  div = u/x + v/y

  mass(u, v) = rou*vol

  stif = emu*vol*[ux;ux]+emu*vol*[uy;uy]+emu*vol*[vx;vx]+emu*vol*[vy;vy]+[div;p]*vol-[p;div]*vol+penaly*vol*[p;p]
  load = [u]*fx*rou*vol+[v]*fy*rou*vol
end
```

逐项对应混合格式的弱形式：

| NML                                               | 数学                                             |
| ------------------------------------------------- | ---------------------------------------------- |
| `emu*vol*([ux;ux] + [uy;uy] + [vx;vx] + [vy;vy])` | $\nu\int\nabla\mathbf{u}:\nabla\mathbf{w}$（黏性） |
| `-[p;div]*vol`                                    | $-\int p\,\nabla\cdot\mathbf{w}$（压力梯度）         |
| `[div;p]*vol`                                     | $\int q\,\nabla\cdot\mathbf{u}$（散度约束）          |
| `penaly*vol*[p;p]`                                | 压力稳定项                                          |
| `mass(u, v) = rou*vol`                            | 速度两个分量各一份质量，压力为零                               |

**压力为零质量**是物理事实：不可压缩约束不含时间导数，`p` 没有质量项。`mass(u, v) = rou*vol` 正是这个意思。

### 11.4 压力稳定：为什么需要 `basis(p = bubble)` {#spec-11-4-压力稳定-为什么需要-basis-p-bubble}

速度和压力不能用同阶插值随便配——必须满足 **inf-sup（LBB）条件**，否则压力场会出现非物理的棋盘振荡。

等阶双线性 $Q_1$-$Q_1$ 不满足 LBB。补救办法之一是给压力加 **bubble 函数**：

$p_h = \sum_i N_i p_i - \frac14\sum_i p_i$

即在压力形函数上叠加一个单元内部的泡状函数。它增加了压力的自由度稳定性而不增加节点未知量。

NML 里就一行：

```nml
  basis(p = bubble)
```

这是**离散化层的知识，不是弱形式的一部分**。它写在公式里是因为它属于"这个场用什么基函数"，而这一点由公式声明。具体的 bubble 形函数长什么样，由 `element` 资源提供（资源目录见《标准库参考》）。

另一个稳定手段是**罚方法**：把约束 $\nabla\cdot\mathbf{u}=0$ 松弛成 $\nabla\cdot\mathbf{u} = -\varepsilon p$。这就是 `penaly*vol*[p;p]` 那一项，`penaly = 1.0e3` 是罚参数。

### 11.5 对流步 `nscbs` {#spec-11-5-对流步-nscbs}

`fepg/formula/ns/splitting/nscbs/nscbs.xy.nml`，**逐字引用**（省略注释）：

```nml
formula nscbs(#flow(un, vn))
  coor(x, y)
  unknown(u, v, p)
  material(rou = 1.0, emu = 0.1, fx = 0.0, fy = 0.0, penaly = 1.0e3)
  runtime(dt)
  vol = vol.xy()
  gun = gradv.xy(un, vn)
  fu = gun[1,1]*un + gun[1,2]*vn
  fv = gun[2,1]*un + gun[2,2]*vn
  lu = u/x*un + u/y*vn
  lv = v/x*un + v/y*vn
  mass(u, v) = vol
  load = -[u]*fu*dt*vol-[v]*fv*dt*vol-[lu]*fu*dt*dt/2*vol-[lv]*fv*dt*dt/2*vol
end
```

文件头注释给出的数学，**逐字引用**：

```nml
// CBS 显式推进:对流项 [grad(u(n))*u(n); du]*dt + [grad(u,t(n))*u(n); du]*dt*dt/2
```

即两阶泰勒展开：

$\int\left(\mathbf{u}^{n+1}-\mathbf{u}^n\right)\cdot\mathbf{w} = -\Delta t\int(\mathbf{u}^n\cdot\nabla)\mathbf{u}^n\cdot\mathbf{w} - \frac{\Delta t^2}{2}\int(\mathbf{u}^n\cdot\nabla)\mathbf{u}^n \cdot (\mathbf{u}^n\cdot\nabla)\mathbf{w}$

代码对应：

| NML                                                 | 数学                                        |
| --------------------------------------------------- | ----------------------------------------- |
| `gun = gradv.xy(un, vn)`                            | $\nabla\mathbf{u}^n$（历史速度的梯度）             |
| `fu = gun[1,1]*un + gun[1,2]*vn`                    | $\mathbf{u}^n\cdot\nabla u^n$（对流项 $x$ 分量） |
| `lu = u/x*un + u/y*vn`                              | $\mathbf{u}^n\cdot\nabla w_u$（对流项的检验端）    |
| `load = -[u]*fu*dt*vol - [lu]*fu*dt*dt/2*vol - ...` | 上面弱形式的四项                                  |

**没有 `stif`。** 对流步是显式推进，不需要装配刚度矩阵。省略 `stif` 就是显式声明"这个公式没有刚度贡献"——后端据此输出 `stiff / null`，而不是生成一个全零的双循环。

**`runtime(dt)` 而不是 `material` 或 `coef`。** `dt` 是求解器运行时提供的全局标量，不是材料参数，也不是需要形函数插值的节点量。

### 11.6 子步工作流 `cbs` {#spec-11-6-子步工作流-cbs}

`fepg/workflow/cbs.nml`，**逐字引用**：

```nml
// workflow cbs — legacy: maclib #cbs
// CBS 分步: 隐式解主场 a, 子步显式解对流场 b (依赖 a)
workflow cbs(#a, #b)
  runtime(dt)
  start(#a)
  solve(#a)
  n = 10
  dt0 = dt
  dt /= n
  for i in 1:n
    solve(#b, method = exp, dep = #a)
  end
  dt = dt0
end
```

结构：先隐式解一次 `#a`，再把 `dt` 缩到 1/10，显式推进 `#b` 十次，最后恢复 `dt`。

> **v0.5 推荐写法**：手工保存/恢复 `dt` 容易在异常路径上漏恢复。语言提供了 `with` 块：
>
> ```nml
> workflow cbs(#a, #b)
>   start(#a)
>   solve(#a)
>   with dt = dt / 10
>     for i in 1:10
>       solve(#b, method = exp, dep = #a)
>     end
>   end
> end
> ```
>
> `with` 块退出时自动恢复。上面的真实语料是 legacy 直译，新代码建议用 `with`。

---

## 第 12 章　对流-扩散与多场耦合 {#spec-第-12-章-对流-扩散与多场耦合}

### 12.1 物理问题：浓度输运 {#spec-12-1-物理问题-浓度输运}

一个标量 $c$（浓度或温度）被速度场 $\mathbf{u}$ 输运：

$\frac{\partial c}{\partial t} = -\nabla\cdot(\mathbf{u}c) = -\mathbf{u}\cdot\nabla c \quad (\text{当 } \nabla\cdot\mathbf{u}=0)$

这是纯对流方程，用 CBS 显式推进：

$\int (c^{n+1}-c^n)\,\delta c = -\Delta t\int (\mathbf{u}^n\cdot\nabla c^n)\,\delta c - \frac{\Delta t^2}{2}\int(\mathbf{u}^n\cdot\nabla c^n)(\mathbf{u}^n\cdot\nabla\delta c)$

### 12.2 `heatcbs` 与 `cvcbs`：结构相同，语义不同 {#spec-12-2-heatcbs-与-cvcbs-结构相同-语义不同}

`fepg/formula/convect/cbs/heatcbs.xy.nml`，**逐字引用**（省略注释）：

```nml
formula heatcbs(#thermal(cn), #flow(un, vn))
  coor(x, y)
  unknown(c)
  material(ek = 0.1, ec = 1.0, q = 0.0)
  runtime(dt)
  vol = vol.xy()
  gcn = grad.xy(cn)
  cf = gcn[1,1]*un + gcn[1,2]*vn
  lc = c/x*un + c/y*vn
  mass = ec*vol
  load = -[c]*cf*dt*vol-[lc]*cf*dt*dt/2*vol
end
```

与 §11.5 的 `nscbs` 逐行同构——同样是 `grad` 求历史梯度、同样两项泰勒展开、同样无 `stif`。差别只在它是标量场（`unknown(c)`）且有两个端口：`#thermal(cn)` 提供历史浓度，`#flow(un, vn)` 提供历史速度。

`fepg/formula/ns/splitting/cvcbs/cvcbs.xy.nml` 的函数体与它**逐字相同**，端口名不同：

```nml
formula cvcbs(#scalar(cn), #flow(un, vn))
```

文件头注释解释了为什么不能合并，逐字引用：

```nml
// 与 `cvcbs`(ns/splitting/cvcbs/cvcbs.xy.nml)函数体完全相同,只差注释:
// cvcbs 解的是纯对流方程 `c,t = - u*grad(c)`(不要求 div(u)=0)。
// legacy 是两条独立 elmlib 别名,`.mdi` 按名字查 registry,故不能合并成一个文件。
```

这是真实工程里的常见情形：**公式的"身份"由它在库里的名字决定，不只是函数体**。端口名的差异（`#thermal` vs `#scalar`）表达了调用方的语义意图。

### 12.3 四场耦合：`cbsuc` {#spec-12-3-四场耦合-cbsuc}

把流动与传热耦合成一个问题：速度场、温度场各自隐式求解，各自的对流步显式推进。

`fepg/models/cbsuc.nml`，**逐字引用**：

```nml
model cbsuc
  coor = xy
  elem = q4
  field
    #a par
      stokefem
    end   
    #b par 
      heat
    end
    #c exp(#state = #a)
      nscbs(#flow = #a)
    end  
    #d exp(#state = #b)
      heatcbs(#thermal = #b, #flow = #a)
    end
  end
  workflow
    bft
    cbsuc(#a, #b, #c, #d)
  end
end
```

四个计算场，四条依赖边：

| 计算场   | 算法                 | 公式                                   | 读                   | 写        |
| ---- | ------------------ | ------------------------------------ | ------------------- | -------- |
| `#a` | `par`              | `stokefem`                           | —                   | 自身状态     |
| `#b` | `par`              | `heat`                               | —                   | 自身状态     |
| `#c` | `exp(#state = #a)` | `nscbs(#flow = #a)`                  | `#a` 的速度            | 累加回 `#a` |
| `#d` | `exp(#state = #b)` | `heatcbs(#thermal = #b, #flow = #a)` | `#b` 的温度 + `#a` 的速度 | 累加回 `#b` |

注意 `#d` 同时依赖两个计算场：温度来自 `#b`，速度来自 `#a`。**这个依赖是单向传热耦合**——温度被流动输运，但不反过来影响流动。若要自然对流（浮力），需要再加一条反向边。

调度 `fepg/workflow/cbsuc.nml`，**逐字引用**：

```nml
// workflow cbsuc — legacy: maclib #cbsuc
// CBS 流体-传热耦合: 两个主场 a,b 隐式, 子步显式解 c(依赖 a) 和 d(依赖 b)
workflow cbsuc(#a, #b, #c, #d)
  runtime(dt)
  start(#a)
  start(#b)
  solve(#a)
  solve(#b)
  n = 10
  dt0 = dt
  dt /= n
  for i in 1:n
    solve(#c, method = exp, dep = #a)
    solve(#d, method = exp, dep = #b)
  end
  dt = dt0
end
```

### 12.4 依赖是显式声明的 {#spec-12-4-依赖是显式声明的}

回顾一下 NML 表达耦合的全部手段：

| 手段                                | 位置                 | 建立什么             |
| --------------------------------- | ------------------ | ---------------- |
| 公式端口 `formula f(#a(u, v))`        | 公式声明               | 这个公式要读哪个计算场的哪些未知量 |
| 调用绑定 `f(#b)` 或 `f(#thermal = #b)` | 计算场体                | 端口绑定到具体计算场        |
| 算法端口 `algorithm exp(#state)`      | 算法声明               | 这个算法要读写哪个计算场的状态   |
| 绑定 `exp(#state = #a)`             | 计算场头                | 算法端口绑定到具体计算场      |
| `dep = #a`                        | workflow 的 `solve` | 调度顺序依赖           |

**没有任何一条是靠命名约定或声明顺序推断的。** 后端从这五类边构造完整的依赖图，用于拓扑排序。这是 NML 与 legacy FEPG（靠 `.io` 文件与 `coef` 隐式传递）最本质的改进。

---

## 第 13 章　电磁场：a-φ 法与复数 {#spec-第-13-章-电磁场-a-φ-法与复数}

### 13.1 物理问题 {#spec-13-1-物理问题}

时谐电磁场（角频率 $\omega$）满足 Maxwell 方程的频域形式。用矢量势 $\mathbf{a}$ 与标量势 $u$ 表述：

$\nabla\times\left(\frac{1}{\mu}\nabla\times\mathbf{a}\right) + (i\sigma - \omega\epsilon)\left(i\omega\mathbf{a} + \nabla u\right) = \mathbf{j}_s$

需要用**规范条件**闭合（否则 $\mathbf{a}$ 不唯一）。常用的是 $\nabla\cdot\mathbf{a}$ 相关的罚项。

复数场的处理：所有量都是复的，NML 用 `|实部; 虚部|` 记法表示复数。

### 13.2 解耦格式 `afid` {#spec-13-2-解耦格式-afid}

a-φ 法可以**解耦**成两步：先解标量势 $u$，再解矢量势 $\mathbf{a}$。

`fepg/models/afid.nml`，**逐字引用**：

```nml
model afid
  coor = xyz
  elem = c8
  quad = g2

  field
    #a ell
      afia(#potential = #b)
    end
    #b ell
      afiu
    end
    #c str
      em(#electric = #a, #potential = #b)
    end
  end

  workflow
    imp(#a)
    imp(#b)
    str(#c, #a)
  end
end
```

三个计算场：

- `#a`：矢量势 $\mathbf{a}$，读 `#b` 的标量势
- `#b`：标量势 $u$
- `#c`：电场恢复，读 `#a` 与 `#b`

`afia` 的文件头注释给出完整方程，**逐字引用**：

```nml
// a-φ 法第二步(矢量势 a 步):
//   [(iσ − ωε)·ω·a; ω·a] + [1/(ω·μ)·curl(a); curl(a)] + [pc/(ω·μ)·div(a); div(a)]
//     = i·(n·h; ω·a) − [i·js; ω·a] − [(iσ − ωε)·grad(u); ω·a]
// 其中 u 是第一步(`afiu`)的解,通过 v0.4.1 端口 `potential(u)` 由调用方
// 的 afiu 字段显式注入 ——不再像 legacy 那样靠 coef + .io 隐式喂入。
```

三项刚度对应：质量型项、旋度项、散度（规范）项。

### 13.3 公式体：复数与库函数 {#spec-13-3-公式体-复数与库函数}

`fepg/formula/emf/3d/harmonic/decouple/afia.xyz.nml`，**逐字引用**（省略部分注释）：

```nml
formula afia(#potential(u))
  coor(x, y, z)
  unknown(ax, ay, az)
  material(sigma = 1.0, epsilon = 1.0, omega = 5.0e1, fmu = 1.0,
       fjxr = 0.0, fjxi = 0.0, fjyr = 0.0, fjyi = 0.0,
       fjzr = 0.0, fjzi = 0.0, pc = 1.0)

  // 对齐 legacy $c6 行
  ai = sigma
  ar = -omega*epsilon
  cr = 0.0
  ci = 1.0
  dxr = cr*fjxr - ci*fjxi
  dxi = ci*fjxr + cr*fjxi
  ...
  ec = 1.0/omega/fmu
  om2 = omega*omega

  // 对齐 legacy `@l vol.xyz n`
  vol = vol.xyz()

  // 对齐 legacy `@l grad.xyz v gu x y z u`:端口变量 u 的梯度
  ux = u/x
  uy = u/y
  uz = u/z

  curla = curl.xyz(ax, ay, az)
  div = div.xyz(ax, ay, az)

  stif = (
      ([ax;ax] + [ay;ay] + [az;az])*vol*om2*|ar;ai|
    + [curla;curla]*|ec;0|
    + [div;div]*|ec*pc;0|
  )

  load = (
      [ax]*vol*omega*|dxr;dxi| - [ax]*ux*vol*omega*|ar;ai|
    + [ay]*vol*omega*|dyr;dyi| - [ay]*uy*vol*omega*|ar;ai|
    + [az]*vol*omega*|dzr;dzi| - [az]*uz*vol*omega*|ar;ai|
  )
end
```


读法要点：

**一、`|re; im|` 是复数构造器。** `|ar;ai|` 表示复数 $a_r + i a_i$。整个公式里没有复数类型声明——复数以"两个实数分量"的形式出现在系数里，后端按复代数展开。

**二、库函数 `curl.xyz` 与 `div.xyz`。** 三维旋度与散度由 `function/pdelib/` 提供（第 17 章）。注意这里用的是无坐标后缀调用的形态 `curl.xyz(...)`——函数名带后缀，直接调用。

**三、端口变量可以求偏导。** `ux = u/x`，其中 `u` 来自 `#potential(u)` 端口。端口变量在公式体里是**符号场**，可以对它做微分运算——这与 `sample`（求积点上的数值采样）不同。

### 13.4 电场恢复 `em` {#spec-13-4-电场恢复-em}

`fepg/formula/emf/3d/harmonic/couple/em.xyz.nml`，**逐字引用**前半段：

```nml
formula em(#electric(axr, axi, ayr, ayi, azr, azi), #potential(ur, ui))
  coor(x, y, z)
  unknown(ex, ey, ez, hx, hy, hz)
  material(sigma = 1.0, epsilon = 1.0, omega = 5.0e1, fmu = 1.0,
       fjxr = 0.0, fjxi = 0.0, fjyr = 0.0, fjyi = 0.0,
       fjzr = 0.0, fjzi = 0.0)

  vol = vol.xyz()

  // ---- curl(a),对齐 legacy 两条 `@l curl.xyz v curlar/curlai` ----
  curlaxr = (azr/y) - (ayr/z)
  curlayr = (axr/z) - (azr/x)
  curlazr = (ayr/x) - (axr/y)
  curlaxi = (azi/y) - (ayi/z)
  curlayi = (axi/z) - (azi/x)
  curlazi = (ayi/x) - (axi/y)

  // ---- h = curl(a) / (σ·μ) ----
  hxr = curlaxr / sigma / fmu
  hyr = curlayr / sigma / fmu
  ...
  // ---- e = grad(u) + ω·a ----
  exr = guxr + omega*axr
  ...
```

这里复数的实部/虚部被**拆成独立变量**（`axr` / `axi`），端口一次传六个量。物理关系是

$\mathbf{H} = \frac{1}{\sigma\mu}\nabla\times\mathbf{a}, \qquad \mathbf{E} = \nabla u + \omega\mathbf{a}$

注意 `hxr = curlaxr / sigma / fmu` 里的两个 `/` 都是**除法**——因为左操作数是普通局部量而非未知量，右操作数是材料参数而非坐标变量。§2.5 的判据在这里自动生效。

### 13.5 耦合格式 `afic` {#spec-13-5-耦合格式-afic}

`fepg/models/afic.nml`，**逐字引用**：

```nml
model afic
  coor = xyz
  elem = c8
  quad = g2

  field
    #a ell
      afi
    end
    #b str
      em(#electric = #a, #potential = #a)
    end
  end

  workflow
    imp(#a)
    str(#b, #a)
  end
end
```

与 `afid` 的差别：**耦合格式只有一个求解场**，`a` 与 $u$ 在同一个计算场里同时解出。于是 `#b` 的两个端口都指向 `#a`。

同一个物理问题，两种离散策略（解耦 vs 耦合），在 NML 里是**两个 model，共用同一批公式资源**。

---

## 第 14 章　热-力耦合家族 {#spec-第-14-章-热-力耦合家族}

### 14.1 热应力的物理 {#spec-14-1-热应力的物理}

温度变化时材料膨胀：

$\varepsilon_{ij}^{\text{th}} = \alpha\,\Delta T\,\delta_{ij}$

总应变 = 机械应变 + 热应变，本构变成

$\boldsymbol{\sigma} = D\left(\boldsymbol{\varepsilon} - \alpha\Delta T\,\mathbf{I}\right)$

展开后，**热效应在弱形式里表现为一个附加载荷项**：

$\int_\Omega \boldsymbol{\sigma}:\delta\boldsymbol{\varepsilon}\,d\Omega = \int_\Omega D\boldsymbol{\varepsilon}:\delta\boldsymbol{\varepsilon}\,d\Omega - \int_\Omega \beta\,\Delta T\,\left(\delta\varepsilon_{xx} + \delta\varepsilon_{yy}\right)d\Omega$

其中 $\beta = \dfrac{E\alpha}{1-2\nu}$。

### 14.2 位移方程：`delheat` {#spec-14-2-位移方程-delheat}

`fepg/formula/solid/elastic/delheat.xy.nml`，**逐字引用**（省略文件头注释）：

```nml
formula delheat(#thermal(tn))
  coor(x, y)
  unknown(u, v)
  material(pe = 1.0e10, pv = 0.3, fu = 0.0, fv = 0.0, rou = 0.0, alpha = 0.0, alfa = 1.0e-5)

  // 体积因子。legacy `@l vol.xy n`
  vol = vol.xy()
  exx = u/x
  eyy = v/y
  exy = u/y + v/x
  fact = pe/(1.0+pv)/(1.0-pv*2.0)*vol
  shear = (0.5-pv)
  ft = (1.0+pv)*pe/(1.0+pv)/(1.0-2.0*pv)*alfa*tn

  mass = rou*vol
  damp = rou*alpha*vol
  stif = fact*((1.0-pv)*[exx;exx] + pv*[exx;eyy] + pv*[eyy;exx] + (1.0-pv)*[eyy;eyy]) + shear*fact*[exy;exy]
  load = [u]*fu*vol + [v]*fv*vol + [exx]*ft*vol + [eyy]*ft*vol
end
```

与 §7.2 的 `del` 对比，**`stif` 一个字没改**——应力-应变关系没变。差异全在 `load`：

```nml
load = [u]*fu*vol + [v]*fv*vol + [exx]*ft*vol + [eyy]*ft*vol
       └── 体积力 ──┘   └──── 热载荷 ────┘
```

`ft = β·ΔT`，乘在应变的检验函数 $[\varepsilon_{xx}]$、$[\varepsilon_{yy}]$ 上。这正是 $- \int\beta\Delta T(\delta\varepsilon_{xx}+\delta\varepsilon_{yy})$。

**热载荷进载荷项，不改刚度。** 这是热应力问题的结构特征：温度场作为已知数据进入，不改变系统的算子。

### 14.3 应力恢复：`selheat` {#spec-14-3-应力恢复-selheat}

`fepg/formula/solid/elastic/selheat.xy.nml`，**逐字引用**（省略注释）：

```nml
formula selheat(#mechanical(u, v), #thermal(tn))
  coor(x, y)
  unknown(dxx, dyy, dxy)
  material(pe = 1.0e10, pv = 0.3, alfa = 1.0e-5)

  vol = vol.xy()
  fact = pe/(1.0+pv)/(1.0-2.0*pv)
  shear = (1.0-2.0*pv)/2.0
  e = gradv.xy(u, v)
  exx = e[1, 1]
  eyy = e[2, 2]
  exy = e[1, 2] + e[2, 1]
  ft = (1.0+pv)*pe/(1.0+pv)/(1.0-2.0*pv)*alfa*tn
  fxx = fact*(1.0-pv)*exx*vol + fact*pv*eyy*vol
  fyy = fact*pv*exx*vol + fact*(1.0-pv)*eyy*vol
  fxy = fact*shear*exy*vol

  mass = vol
  stif = 0.0*[dxx;dxx]
  load = [dxx]*fxx*vol + [dyy]*fyy*vol + [dxy]*fxy*vol - [dxx]*ft*vol - [dyy]*ft*vol
end
```

与 §7.4 的 `sel` 相比：`load` 多了 `- [dxx]*ft*vol - [dyy]*ft*vol`。

**热应力要从总应变里减掉热应变**才是机械应力：$D(\varepsilon - \varepsilon^{\text{th}})$。符号是减号，与 `delheat` 里的加号相反——因为那边是"移到右端的载荷"，这边是"从应力中扣除"。

### 14.4 完整程序 `hel` {#spec-14-4-完整程序-hel}

`fepg/models/hel.nml`，**逐字引用**：

```nml
model hel
  coor = xy
  elem = q4
  field
    #a ell
      heat
    end  
    #b ell
      delheat(#thermal = #a)
    end  
    #c str
      selheat(#mechanical = #b, #thermal = #a)
    end
  end
  workflow
    imp(#a)
    imp(#b)
    str(#c, #b)
  end
end
```

三个计算场，一条链式依赖：

```
#a (温度)  ──#thermal──>  #b (位移)  ──#mechanical──>  #c (应力)
    └──────────#thermal──────────────────┘
```

workflow 三句：解温度、解位移、恢复应力。顺序即依赖顺序。

### 14.5 整个家族 {#spec-14-5-整个家族}

同一套模式的五种本构：

| 模板          | 位移公式        | 应力公式        | 本构    |
| ----------- | ----------- | ----------- | ----- |
| `hel.nml`   | `delheat`   | `selheat`   | 热弹性   |
| `hev.nml`   | `devheat`   | `sevheat`   | 热黏弹性  |
| `hep.nml`   | `depheat`   | `sepheat`   | 热弹塑性  |
| `hepv.nml`  | `depvheat`  | `sepvheat`  | 热黏弹塑性 |
| `hfini.nml` | `dfiniheat` | `sfiniheat` | 热有限变形 |

它们的 model 结构**完全一致**——三个计算场、两个端口、三句 workflow。差别只在公式资源名与算法选择：

```nml
// hep.nml —— 塑性需要非线性迭代
  #b ellp
    depheat(#thermal = #a)
  end
  workflow
    imp(#a)
    nimp(#b)
    str(#c, #b)
  end
```

`hell` 家族用 `ell` + `imp`；`hep` 用 `ellp` + `nimp`（非线性迭代）。**改本构只换公式与算法，不动架构。**

这就是 NML 组合性的全部含义：把"物理"（公式）、"代数求解"（算法）、"调度"（工作流）、"离散"（单元/积分）四件事正交拆开，于是新问题 = 已有资源的新组合。

---

---

# 第四部分　扩展语言能力

前三部分用的是现成资源。这一部分讲函数库、算法与工作流这些核心语言资源的组织方式，以及它们如何配合完成建模与调度。

---

## 第 17 章　函数库 `function` {#spec-第-17-章-函数库-function}

### 17.1 什么时候需要函数 {#spec-17-1-什么时候需要函数}

三种情况：

1. **重复出现的微分算子**——梯度、散度、旋度、变形梯度
2. **几何量**——积分测度因子、坐标变换
3. **需要返回张量/矩阵的计算**——单个赋值表达式写不出来的东西

`fepg/function/pdelib/calculus.xy.nml`，**逐字引用**（省略注释）：

```nml
// grad.xy(u) = (u/x, u/y) -- 用于构造 func 段标量偏导
function grad.xy(u)
  coor(x, y)
  return ten(u/x, u/y)
end

// gradv.xy(u, v) = ((u/x, u/y), (v/x, v/y)) -- 用于 2D 矢量梯度
function gradv.xy(u, v)
  coor(x, y)
  return ten((u/x, u/y), (v/x, v/y))
end

// div.xy(u, v) = u/x + v/y -- 散度,标量返回
function div.xy(u, v)
  coor(x, y)
  return u/x + v/y
end

// vel.xy(un, vn) = (un, vn) -- 用于把 coef 速度组装为矢量
function vel.xy(un, vn)
  coor(x, y)
  return ten(un, vn)
end

// vol.xy() = 1.0 -- 体积因子
function vol.xy()
  coor(x, y)
  return 1.0
end
```

`ten(...)` 是张量构造器。`ten(u/x, u/y)` 是一阶张量（2 分量），`ten((u/x, u/y), (v/x, v/y))` 是二阶张量（2×2）。

### 17.2 坐标后缀是函数标识的一部分 {#spec-17-2-坐标后缀是函数标识的一部分}


`grad.xy` / `grad.rz` / `grad.xyz` 是**不同的函数**，不是重载。函数库按坐标后缀组织：`calculus.x` / `calculus.xy` / `calculus.xyz` / `calculus.r` / `calculus.rz` / `calculus.rs` / `calculus.rso` / `calculus.ro` / `calculus.roz` / `calculus.s` / `calculus.so` / `calculus.oz`。

调用时写全名（如 `gradv.xy(un, vn)`），或按上下文环境解析（某些后端允许写 `gradv(un, vn)`）。**写全名更明确**，本指南的所有真实示例都写全名。

### 17.3 纯函数与外部过程 {#spec-17-3-纯函数与外部过程}

函数库里有两类 `function`，语义完全不同：

| 类别        | 特征                   | 谁能调用                                              |
| --------- | -------------------- | ------------------------------------------------- |
| **纯函数**   | 函数体是数学表达式，无副作用       | `formula` / `algorithm` / `workflow` / `function` |
| **外部过程壳** | 函数体是 `$name(...)` 调用 | **只有** `algorithm` / `workflow` / `function`      |

`calculus.xy.nml` 里的 `revmatri`（矩阵求逆）就是外部过程壳，**逐字引用**：

```nml
// 与上面 6 个纯函数的区别:这些 function 的**函数体是外部过程调用**,
// 不是数学表达式。effect 被推断为 `External`,因此:
//   - formula **不能**调用它们(formula 只允许 Pure 函数)
//   - algorithm/workflow/function 可以调用,并登记 ExternalDependency
//
// 这个限制是对的:`invm` 原地修改矩阵、通过额外参数回传行列式、
// 对奇异矩阵有自身的容错策略 —— 把它伪装成 `inv(d)` 纯函数会掩盖这些语义。

function revmatri(m, matr)
  coor(x, y)
  $invm(m, matr, det)
end
```

这个限制的理由很实在：矩阵求逆会原地修改矩阵、有自身的奇异容错策略。把它伪装成 `inv(d)` 这样的纯函数，会把这些语义藏起来。

也正因如此，`sep.xy.nml` 里求逆要绕一步，**逐字引用**：

```nml
  // legacy `@l revmatri n 2 d` 就地求逆 d。这里用独立临时量 dcomp，
  // 不重定义 d —— bridge 内联求值遇到 `d -> d` 自引用会无限展开。
  dcomp = d
  $invm(2, dcomp, det)
```

### 17.4 微分算子的完整族 {#spec-17-4-微分算子的完整族}

`calculus.xy.nml` 里已迁移的算子：

| 函数                | 数学                                                  | 返回             |
| ----------------- | --------------------------------------------------- | -------------- |
| `grad.xy(u)`      | $\nabla u$                                          | 2 分量向量         |
| `gradv.xy(u, v)`  | $\nabla(u, v)$                                      | 2×2 张量         |
| `div.xy(u, v)`    | $\nabla\cdot(u,v)$                                  | 标量             |
| `curl.xy(u, v)`   | $\partial v/\partial x - \partial u/\partial y$     | 标量（二维退化）       |
| `vcurl.xy(u)`     | $(\partial u/\partial y, -\partial u/\partial x)$   | 2 分量（流函数的无散速度） |
| `deform.xy(u, v)` | $(\varepsilon_{xx}, \varepsilon_{yy}, \gamma_{xy})$ | 3 分量（Voigt）    |
| `vol.xy()`        | 测度因子                                                | 标量             |
| `gmgradv.xy(...)` | 界面广义梯度                                              | 2×2 张量         |

`gmgradv.xy` 是个有意思的例子，**逐字引用**其注释：

```nml
// **坐标只有 `x`**(legacy 形参表为证:`gmgradv.xy(x,ua,...)`,没有 y)——
// 后缀 `xy` 命名的是**环境**坐标系,单元自身是嵌在其中的一维界面。
//
// 注:`frac(ua, h)` 在此处不承重(`h` 是形参不是坐标,`ua/h` 本就不会被
// 当成导数),但仍统一写成 frac —— 让"显式除法一律 frac"这条读法在整个
// pdelib 里无例外,读者不必先判断分母是不是坐标才知道这一项是什么。
```

最后一句是一条很好的编码纪律：**宁可多写，不要依赖读者的上下文判断。**

---

## 第 18 章　算法 `algorithm` {#spec-第-18-章-算法-algorithm}

### 18.1 结构 {#spec-18-1-结构}

```ebnf
algorithm_decl = "algorithm" ident [ "(" params ")" ] nl { item nl } "end" ;
```

组成块：

| 块              | 作用                                 |
| -------------- | ---------------------------------- |
| 属性             | `lumped` / `domain`                |
| `initial(...)` | 声明需要初始化的状态量                        |
| `runtime(...)` | 声明运行时提供的量（`time` / `dt`）           |
| `coef(...)`    | 单元核通道声明                            |
| 张量声明           | `S::ten(2)` / `F::ten(1)`          |
| `precompute`   | 每次 `solve` 重算一次的共享常量               |
| `equation`     | 装配代数系统：`matrix` / `mass` / `force` |
| `solution X`   | 解出 `X` 后的更新逻辑                      |

### 18.2 最简算法：椭圆型 {#spec-18-2-最简算法-椭圆型}

`fepg/algorithm/ell.nml`，**逐字引用**：

```nml
// algorithm ell — legacy: sch/ell.sch
// 稳态椭圆: S*U = F
algorithm ell
  S::ten(2)
  F::ten(1)

  equation
    matrix = [S]
    force = [F]
  end

  solution U
    write(unod, U)
  end
end
```

就这些。`[S]` 是公式装配出的刚度矩阵，`[F]` 是载荷向量，`matrix = [S]` + `force = [F]` 就是 $KU = F$。

对比 §6.3 的 `parb`：多一个 `M`、`read(unod, U)`、`matrix = [S]*dt + [M]`。**稳态与瞬态的全部差别就在这几行。**

### 18.3 张量声明与装配记号 {#spec-18-3-张量声明与装配记号}

```nml
  S::ten(2)      // 二阶张量 = 矩阵
  F::ten(1)      // 一阶张量 = 向量
```

`::ten(n)` 声明阶数，维数由后端从离散推出。

装配记号：

| 写法                | 含义          |
| ----------------- | ----------- |
| `[S]`             | 装配后的矩阵      |
| `[F]`             | 装配后的向量      |
| `[S*U]` 或 `[M*U]` | 装配后的矩阵-向量积  |
| `[a; b]`          | （仅公式层）弱形式配对 |

算法层里方括号只包**单个字母或单个乘积**——因为它的意思是"取这个贡献槽装配出来的离散对象"。

### 18.4 全库算法一览 {#spec-18-4-全库算法一览}

| 算法                                           | 求解的方程                                                                             | 用途                 |
| -------------------------------------------- | --------------------------------------------------------------------------------- | ------------------ |
| `ell`                                        | $SU=F$                                                                            | 稳态椭圆型              |
| `par`                                        | $(M + \tfrac{\Delta t}{2}S)U^{n+1} = MU^n - \tfrac{\Delta t}{2}SU^n + \Delta t F$ | 抛物型，Crank-Nicolson |
| `parb`                                       | $(M+\Delta t\,S)U^{n+1} = MU^n + \Delta t F$                                      | 抛物型，后向欧拉，**集中质量**  |
| `pard`                                       | 同上                                                                                | 抛物型，后向欧拉，**一致质量**  |
| `newmark`                                    | Newmark-β                                                                         | 结构动力学              |
| `newmarkr`                                   | Newmark + Rayleigh 阻尼                                                             | 结构动力学              |
| `wave` / `waveU` / `waveUr`                  | 波动方程                                                                              | 结构动力学              |
| `wavev` / `wavevr`                           | 波动方程（速度形式）                                                                        | 结构动力学              |
| `waveexp*`                                   | 显式波动                                                                              | 显式时间推进             |
| `exp`                                        | $W = S^{-1}F$，$u \mathrel{+}= W$                                                  | 显式增量更新             |
| `str`                                        | $W = S^{-1}F$（用质量矩阵）                                                              | 派生场恢复              |
| `load`                                       | 只装配、写状态                                                                           | 载荷计算               |
| `nell` / `nellp` / `ellp` / `ellpv`          | 非线性椭圆/抛物                                                                          | 带松弛与步长控制           |
| `nparb` / `nnewmark` / `nnewmarkr` / `nwave` | 非线性时间积分                                                                           | 带松弛                |

命名规律：`n` 前缀 = 非线性（带迭代与松弛），`r` 后缀 = Rayleigh 阻尼，`exp` = 显式。

### 18.5 `lumped`：一个真实的坑 {#spec-18-5-lumped-一个真实的坑}

全库 30 个算法里，**只有 `pard` 写 `lumped = false`**，其余全是 `lumped = true`。

这不是随意的。`fepg/models/cbsucmix.nml` 里有一段关于它的详细论证，**逐字引用**：

```nml
// 原因:`pard` 是全库 30 个 .sch 里唯一的 `mdty d`(sch/pard.sch:6),
// 要求单元核交出**一致质量矩阵** emass(N,N);而 `stokemix`
// 交出的是**集中质量向量** emass(N)。两侧对不上,且驱动
// f/ecbsucmixa.f90:114 `allocate(Em(k,k))` 从不清零,k=22 —— legacy 产物
// 只写 22 个数落进 Em(:,1),其余 462 格是堆内存残渣...
```

也就是说：**`pard` 与集中质量公式配对会产生未定义行为**，legacy 里根本不校验这一对。NML 把 `lumped` 提到算法层显式声明，正是为了让这个配对可检查。

推论：**换算法时一定要确认它的 `lumped` 与公式提供的质量形态是否匹配。** 这不是可省略的细节。

### 18.6 `domain` 属性 {#spec-18-6-domain-属性}

```nml
algorithm str
  lumped = true
  domain = boundary
  ...
```

`domain = volume | boundary` 声明算法参与哪类装配。边界装配的算法（`str` / `exp` / `load`）必须显式写 `domain = boundary`；只做状态更新或线性代数的算法不需要写，也不该获得一个虚假的积分域。

**不得用算法名或计算场名推断**——`str` 是边界算法这件事，由 `domain = boundary` 这一个地方表达。

---

## 第 19 章　工作流 `workflow` {#spec-第-19-章-工作流-workflow}

### 19.1 工作流做什么 {#spec-19-1-工作流做什么}

workflow 管**调度**：计算场的初始化、求解、时间推进、非线性循环、子步。它不描述物理，也不描述代数。

三条原语：

| 语句                                                | 含义        |
| ------------------------------------------------- | --------- |
| `start(#a)` / `start(#a, method = exp)`           | 初始化场的运行状态 |
| `solve(#a)` / `solve(#a, method = str, dep = #b)` | 执行一次求解或更新 |
| `read(sys, tmax, dt)` / `write(result)`           | 域 I/O     |

`algorithm` **不能**调用这些——调度在算法层是禁区。反过来，workflow 也不描述装配。这条边界保证了"求解步"与"调度策略"可以独立替换。

### 19.2 全库工作流 {#spec-19-2-全库工作流}

| 工作流               | 签名                | 语义                                       |
| ----------------- | ----------------- | ---------------------------------------- |
| `imp`             | `(#a)`            | 隐式：`start` + `solve`                     |
| `nimp`            | `(#a)`            | 非线性隐式：`start` + `while nend == 0: solve` |
| `exp`             | `(#target, #dep)` | 显式：`start(exp)` + `solve(exp, dep)`      |
| `nexp`            | `(#target, #dep)` | 非线性显式迭代                                  |
| `str`             | `(#target, #dep)` | 应力恢复：`solve(str, dep)`                   |
| `strsp`           | `(#target, #dep)` | 异阶离散的应力恢复                                   |
| `bft`             | —                 | 时间步控制：`time += dt`，设置 `nstop`            |
| `cbs`             | `(#a, #b)`        | CBS 分步：隐式一次 + 显式十子步                      |
| `cbssp`           | `(#a, #b)`        | CBS 分步，异阶离散                              |
| `cbsuc`           | `(#a,#b,#c,#d)`   | CBS 流动-传热耦合                              |
| `sp1` / `sp2`     | `(..., n)`        | 通用子步（子步数为参数）                             |
| `explm` / `implm` | —                 | Lagrange 乘子法                             |

### 19.3 非线性循环 {#spec-19-3-非线性循环}

`fepg/workflow/nimp.nml`，**逐字引用**：

```nml
// workflow nimp — legacy: maclib #nimp
// 非线性隐式迭代: START a / itn=1 / itnmax=50 / nend=0 / do while(nend==0) SOLVc a
workflow nimp(#a)
  start(#a)
  itn = 1
  itnmax = 50
  nend = 0
  while nend == 0
    solve(#a)
  end
end
```

`nend` 由算法在 `solution` 段设置（收敛则置 1）。**收敛判据在算法里，循环结构在工作流里**——这个分工让同一套迭代逻辑可以服务不同判据。

### 19.5 `runtime` 的可写性 {#spec-19-5-runtime-的可写性}

| 位置          | `time` / `dt` 可写吗 |
| ----------- | ----------------- |
| `formula`   | **只读**            |
| `algorithm` | **只读**            |
| `workflow`  | **可写**            |
| `function`  | 只读                |

只有 workflow 能推进时间。这就是为什么时间步控制必须是 workflow（`bft`）而不是 algorithm。

临时改 `dt` 用 `with` 块，退出时自动恢复（§11.6）。

### 19.6 I/O 逻辑域 {#spec-19-6-i-o-逻辑域}

workflow 与 algorithm 通过逻辑域读写数据：

| 域        | 内容                     |
| -------- | ---------------------- |
| `sys`    | 系统与分析控制参数（`tmax`、`dt`） |
| `mesh`   | 网格拓扑与坐标                |
| `mat`    | 材料参数                   |
| `bc`     | 边界条件                   |
| `result` | 输出场与派生结果               |
| `log`    | 诊断输出                   |
| `unod`   | 计算场局部持久状态               |
| `mhs`    | 材料历史（单元 × 求积点）         |

```nml
read(sys, tmax, dt)
write(result)
read(unod, U)
write(mhs, str)
```

前六个是**真实的外部 I/O**（文件、数据库、前处理系统）；`unod` 与 `mhs` 是抽象持久域，不访问文件系统（第 10 章）。具体格式（GiD、VTK、文本）属于后端绑定，不在语言层。

---

---

# 附录

## 附录 A　物理方程 → NML 速查 {#spec-附录-a-物理方程-nml-速查}

| 物理问题            | 控制方程                                                                    | 弱形式关键项                                                   | NML 片段                                    |
| --------------- | ----------------------------------------------------------------------- | -------------------------------------------------------- | ----------------------------------------- |
| Poisson / 稳态热传导 | $-\nabla\cdot(k\nabla u)=q$                                             | $\int k\nabla u\cdot\nabla w$                            | `ek*vol*([u/x;u/x]+[u/y;u/y])`            |
| 轴对称热传导          | 同上，柱坐标                                                                  | $\int k\nabla u\cdot\nabla w\,r\,dr\,dz$                 | `vol=vol.rz()` + 同上                       |
| 瞬态热传导           | $\rho c\,\partial_t u-\nabla\cdot(k\nabla u)=q$                         | 质量 + 刚度                                                  | `mass=ec*vol`，算法 `parb`                   |
| 对流换热边界          | $-k\partial_n u=\alpha(u-u_b)$                                          | $\int\alpha u w$ / $\int\alpha u_b w$                    | `stif=alpha*[u;u]`，`load=eb*[u]`          |
| 面力边界            | $\boldsymbol{\sigma}\cdot\mathbf{n}=\mathbf{t}$                         | $\int\mathbf{t}\cdot\mathbf{w}$                          | `load=[u]*fu+[v]*fv`                      |
| 线弹性（平面应变）       | $\sigma_{ij,j}+f_i=0$                                                   | $\int\boldsymbol{\sigma}:\delta\boldsymbol{\varepsilon}$ | 见 §7.2 `del.xy`                           |
| 热弹性             | 含 $\alpha\Delta T$                                                      | 附加热载荷                                                    | `load += [exx]*ft*vol+[eyy]*ft*vol`       |
| 有限变形            | Green-Lagrange 应变                                                       | 变形梯度修正刚度                                                 | 见 §9.4 `dfini.xy`                         |
| 斯托克斯          | $-\nu\nabla^2\mathbf{u}+\nabla p=\mathbf{f}$, $\nabla\cdot\mathbf{u}=0$ | 黏性 + 压力 + 罚                                              | 见 §11.3 `stokefem`                        |
| 对流输运            | $\partial_t c=-\mathbf{u}\cdot\nabla c$                                 | 两阶泰勒显式                                                   | `load=-[c]*cf*dt*vol-[lc]*cf*dt*dt/2*vol` |
| 时谐电磁场           | $\nabla\times(\mu^{-1}\nabla\times\mathbf{a})+\cdots$                   | 旋度 + 散度规范                                                | `[curla;curla]*\|ec;0\|`                  |
| 应力恢复            | $L^2$ 投影                                                                | 质量矩阵作系统矩阵                                                | `mass=vol`，`stif=0.0*[dxx;dxx]`           |

## 附录 B　常见错误与纠正 {#spec-附录-b-常见错误与纠正}

| 不要这样写                            | 建议这样写                                    | 理由                                    |
| -------------------------------- | ---------------------------------------- | ------------------------------------- |
| `disp(u)`                        | `unknown(u)`                             | v0.5 起 `disp` 退役为别名                   |
| `integ(g2)`（公式层）                 | `quadrature(gauss.g2)` / `quad(g2)`      | `integ` 退役为别名；model 层 `integ = g2` 改 `quad = g2` |
| 在弱形式里省略 `vol`                    | 每个双线性形式显式乘 `vol`                          | `vol` 是测度因子，换坐标系时必须带上                 |
| 把 `vol` 当成雅可比行列式              | `vol` 只给测度因子                             | 雅可比行列式与求积系数由装配侧乘入，重复乘会错             |
| `coef(gx, gy)` 表示几何坐标            | `coordinate(r, z, source = parent)`      | `coef` 的语义是节点量插值                      |
| `coef(un)` 表示当前场采样               | `sample(un <- u, layer = iterate)`       | `sample` 才是求积点采样                      |
| `coef(un, vn)` 作为耦合场             | 公式端口 `formula f(#a(u, v))`               | 耦合必须显式声明为端口                           |
| `formula selheat(mechanical(t))` | `formula selheat(#mechanical(t))`        | 端口名必须带 `#`                            |
| `selheat(mechanical = #temp)`    | `selheat(#mechanical = #temp)`           | 具名键必须带 `#`                            |
| `e(1, 2)` 索引                     | `e[1, 2]`                                | v0.5 起圆括号索引退役                         |
| `value(#a.u)`                    | 形式输入端口 + 调用处计算场实参                         | v0.4.x 起已移除                           |
| `dot(UE, UE)`                    | `[UE; UE]`                               | v0.4.x 起已移除                           |
| `rz` 形式里写 `u/r` 表示除法             | `frac(u, r)`                             | `u/r` 在 `formula` 中恒为微分               |
| 在 `formula` 里改 `dt`              | 在 `workflow` 里用 `with dt = ...`          | `runtime` 量在公式层只读                     |
| 手工保存/恢复 `dt`                     | `with dt = dt / 10 ... end`              | 异常路径会漏恢复                              |
| 边界形式写三维 `coor`                   | `coor` 声明边界**自身**的参数坐标                   | 三维体的边界面是二维的                           |
| 边界形式省略局部 `coor`                  | 保留 `coor(x, source = local)`             | `source = parent` 是追加，不取代             |
| `matstate(str(3))`               | `array(str(3))` + `read/write(mhs, str)` | v0.5 起 `matstate` 退役                  |
| `$sqrt(eyp)`                     | `sqrt(eyp)`                              | v0.5 起内建裸写                            |
| `boundary = true`（algorithm）     | `domain = boundary`                      | v0.5 起改名为 `domain`                    |
| 在核心 NML 里写 `on gamma_hot`        | 通过 `bc` 或后端专用规范绑定                          | 边界集合不在语言层                             |
| 在弱形式里塞单元循环                       | 只写弱形式                                    | 循环由代码生成器产出                            |

## 附录 C　语料索引：23 个模板对照表 {#spec-附录-c-语料索引-23-个模板对照表}

`fepg/models/` 下的全部模板：

| 模板             | 物理问题            | 公式                                        | 算法                       | 工作流                    |
| -------------- | --------------- | ----------------------------------------- | ------------------------ | ---------------------- |
| `laplace.nml`  | Laplace/Poisson | `lapla`                                   | `ell`                    | `imp`                  |
| `heat.nml`     | 稳态热传导           | `heat` + `hfbc`                           | `ell`                    | `imp`                  |
| `heatd.nml`    | 瞬态热传导           | `heat` + `heatfbc`                        | `parb`                   | `bft` + `imp`          |
| `el.nml`       | 线弹性静力           | `del` + `stres` / `sel`                   | `ell` / `str`            | `imp` + `str`          |
| `elsp.nml`     | 线弹性（异阶）         | 同上                                        | 同上                       | `imp` + `strsp`        |
| `eld.nml`      | 弹性动力学           | 同上                                        | `waveUr` / `str`         | `bft` + `imp` + `str`  |
| `wave.nml`     | 波动              | 同上                                        | `wave` / `str`           | `bft` + `imp` + `str`  |
| `newmark.nml`  | 结构动力学           | 同上                                        | `newmark` / `str`        | `bft` + `imp` + `str`  |
| `ep.nml`       | 弹塑性             | `dep` + `stres` / `sep`                   | `ellp` / `str`           | `bft` + `nimp` + `str` |
| `damfb.nml`    | 无压渗流自由面         | `dam` / `gra`                             | `nell` / `str`           | `nimp` + `str`         |
| `hel.nml`      | 热弹性             | `heat` / `delheat` / `selheat`            | `ell` / `ell` / `str`    | `imp` ×2 + `str`       |
| `hev.nml`      | 热黏弹性            | `heat` / `devheat` / `sevheat`            | `ell` / `ellp` / `str`   | `imp` + `nimp` + `str` |
| `hep.nml`      | 热弹塑性            | `heat` / `depheat` / `sepheat`            | `ell` / `ellp` / `str`   | `imp` + `nimp` + `str` |
| `hepv.nml`     | 热黏弹塑性           | `heat` / `depvheat` / `sepvheat`          | 同上                       | 同上                     |
| `hfini.nml`    | 热有限变形           | `heat` / `dfiniheat` / `sfiniheat`        | 同上                       | 同上                     |
| `cbs.nml`      | 不可压缩流动（CBS）     | `stokefem` / `nscbs`                      | `par` / `exp`            | `bft` + `cbs`          |
| `cbsmix.nml`   | 同上，Q9           | `stokemix` / `nscbs`                      | `par` / `exp`            | `bft` + `cbs`          |
| `cbsmixsp.nml` | 同上，异阶           | `stmixd` / `nscbs`                        | `pard` / `exp`           | `bft` + `cbssp`        |
| `cbsuc.nml`    | 流动 + 传热         | `stokefem` / `heat` / `nscbs` / `heatcbs` | `par`×2 / `exp`×2        | `bft` + `cbsuc`        |
| `cbsucmix.nml` | 同上，Q9           | `stmixd` / `heat` / `nscbs` / `heatcbs`   | `pard` / `par` / `exp`×2 | `bft` + `cbsuc`        |
| `cbsnscv.nml`  | 流动 + 浓度         | `stokefem` / `heat` / `nscbs` / `cvcbs`   | `par`×2 / `exp`×2        | `bft` + `cbsuc`        |
| `afic.nml`     | 时谐电磁场（耦合）       | `afi` / `em`                              | `ell` / `str`            | `imp` + `str`          |
| `afid.nml`     | 时谐电磁场（解耦）       | `afia` / `afiu` / `em`                    | `ell`×2 / `str`          | `imp`×2 + `str`        |

观察这张表能看出 NML 的组合性：**23 个物理问题，用到的算法不超过 12 种，工作流不超过 9 种。** 新问题的成本主要在写公式，其余几乎都是现成资源的重新组合。
