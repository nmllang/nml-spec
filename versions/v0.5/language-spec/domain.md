---
id: v0.5-language-spec-domain
title: NML语言规范 · 数据来源、计算场与逻辑域
status: draft
nml_version: '0.5'
updated: '2026-09-15'
canonical: /v0.5/language-spec/domain/
translation: false
---

# NML语言规范 · 数据来源、计算场与逻辑域（v0.5-draft）

## 第 13 章　数据来源 {#spec-第-13-章-数据来源}

本章定义公式与 algorithm 可以读取的数据来源：材料与参数、坐标、采样、运行时量、具名状态。

v0.5 把公式 / 算法体内可读写的所有数据，按**来源**严格分为 6 类：坐标变量（`coordinate`）、材料性质（`material`）、固定参数（`parameter`）、当前场采样（`sample`）、运行时量（`runtime`）、算法跨调用持久（`name::state`）。这种分化是 v0.5 修订的核心目的：消除 legacy `coef(...)` 中"四种含义混用"导致的来源歧义。

### 13.1　`material` 与 `parameter` {#spec-13-1-material-与-parameter}

`material(...)` 表示本构或材料性质；`parameter(...)` 表示模型或公式的固定数值参数。两者可由同一参数文件提供，但不因此具有相同语义；读取顺序、文件格式与参数文件布局属于所选 backend，不由关键字决定。

```nml
material(pe = 1.0e10, pv = 0.3)
parameter(alfa = 1.0e-5)
```

四字符短写：`mate(...)` 是 `material(...)` 的别名；`para(...)` 是 `parameter(...)` 的别名。两者**不可互换**：`mate(pe, pv)` 与 `para(pe, pv)` 在同一公式中同时出现时，`pe` 与 `pv` 是两个不同角色——同一公式中同名属于别名冲突。

### 13.2　`coordinate` {#spec-13-2-coordinate}

`coordinate(...)`（短写 `coor`）声明公式使用的几何坐标变量。公式体内可直接读取坐标值。

```nml
formula heatbc: boundary
  coor(x, source = local)
  coordinate(r, z, source = parent)
  unknown(u)
  material(eh = 1.0e-6, ef = 4.0e-4)
  stiffness = eh * r * [u; u]
  load = ef * z * [u]
end
```

`source` 的默认值为 `parent`，表示当前积分域对应父单元的物理坐标；这是域公式与现有 FEPG 边界公式的兼容语义。只有使用边界局部参数时才显式指定 `source = local`。

注意边界公式的局部坐标声明必须保留：它声明边界积分域自身的参数坐标，决定局部核的坐标维数；`source = parent` 的父单元物理坐标是在其之上的**追加**声明，不取代局部坐标。

`coordinate(...)` 是 v0.4.2 已有的几何坐标声明；在 v0.5 中它同时承担 legacy 中"以 `coef(gx, gy)` 表示几何坐标"的错误用法的语义纠正——迁移时直接删除 `coef(gx, gy)`，并改用 `coordinate(r, z, source = parent)`。详见 迁移指南 §3.3（筹备中）。

### 13.3　`sample` {#spec-13-3-sample}

`sample(...)` 只表示当前场或明确计算场端口在积分点 / 边界积分点的离散采样，**不**表示材料参数、坐标或任意外部变量：

```nml
sample(un <- u, vn <- v, layer = iterate)
```

`sample` 的左侧变量必须在同一公式中声明，右侧必须是当前计算场或已声明端口中可采样的未知量。禁止把 `sample` 用作坐标别名：例如 `sample(gx <- r)` 不合法。

`layer` 的候选值为：

| `layer`     | 含义                      |
| ----------- | ----------------------- |
| `iterate`   | 当前非线性迭代的场值；每轮迭代可更新      |
| `previous`  | 当前时间步 / 求解调用开始前保留的上一层场值 |
| `committed` | 最近一次收敛并接受的场值            |

`iterate`、`previous`、`committed` 三不同语义，不得互换。核心语言不规定所有执行环境都必须提供三层存储；所选后端专用规范必须声明支持的层以及省略 `layer` 时的默认值。为保证跨后端可复现，涉及非线性或历史相关计算的公式应显式写出 `layer`。

当前兼容默认值是 `iterate`，不是 `committed`。需要 committed / rollback 语义时，必须由新的 runtime/backend 显式提供，不能从 `unod` 或变量名推断。

### 13.4　`runtime` {#spec-13-4-runtime}

`runtime(...)` 声明由求解器运行过程提供或更新的量，例如：

```nml
runtime(time, dt, iteration)
```

`runtime` 描述数据的生命周期和来源，不规定实现载体。Fortran backend 可以把它下译为显式 `solver_context` 参数、模块对象或兼容桥接变量；C/C++ backend 可以使用 `SolverContext`；Rust/Julia backend 可以使用上下文对象。NML 不固定变量名集合，但标准库可约定 `time`、`dt` 等通用名称。

可写性约束（v0.5 收紧）：

| 位置        | 可写性                                 |
| --------- | ----------------------------------- |
| formula   | **只读**（v0.5 起；旧实现可写但应转为 workflow 写） |
| algorithm | **只读**（v0.5 起）                      |
| workflow  | **可写**（临时覆盖 `dt` 等用 `with` 块）       |
| function  | 只读                                  |

`imate` 不属于公式运行时变量。它是 FEPG 中用于选择材料记录的内部索引，若 backend 需要它，应由材料 / 单元运行时上下文管理，不能要求用户在 NML 中声明。

#### 13.4.1　`preset`：io 域变量的默认值预设 {#spec-13-4-1-preset-io-域变量的默认值预设}

`preset(<io域>, <变量> = <值>, ...)` 在模型/算法层为 io 域变量预设**默认值**：

```nml
preset(sys, tmax = 3.0, dt = 1.0)
```

语义：

1. **默认值而非赋值**：`preset` 声明的值是后端生成问题描述（如 GiD `.prb`）时写出的初始值；求解器运行时仍按 `read(sys, ...)` 从问题描述读入，后者覆盖预设值。它不改变 `runtime(...)` 的可写性约束（§13.4 表），因为预设的是输入文档的默认值，不是运行期写操作。
2. **与 `read`/`write` 同族**：第一个实参是 io 域名（`sys`/`mesh`/`mat`/`bc`/`result`/`log`），与 `read`/`write` 的域集合一致；当前只有 `sys` 域（系统参数，如 `tmax`、`dt`）有已定义的消费通路，其余域的 `preset` 保留给后续扩展，backend 应给出可见诊断而不是静默丢弃。
3. **位置**：`model` 顶层、`workflow`、`algorithm` 体内允许；`formula` 体内不允许（与 `read`/`write` 同约束，§9.2）。
4. **覆盖序**：同一变量多次 `preset` 时后写覆盖先写（与赋值同序语义）；`read(sys, ...)` 读入的外部值在运行时覆盖预设值。

### 13.5　`name::state` {#spec-13-5-name-state}

`name::state` 声明 algorithm 的局部持久标量，对应 Fortran `save` / C/C++ `static`：

```nml
cc::state = 1.0
```

它在 algorithm 跨调用之间保持；典型用途是迭代计数（`itn`）、收敛加速因子（`cc`）。v0.5 保留此语法，不引入 `persistent(...)` 替代。

约束：

1. **禁止隐式提升**：backend 不得把用户未声明状态的普通局部变量自动提升为跨调用持久变量。
2. **存储细节不进语言层**：如果变量只是 emitter 的缓存、临时工作数组或 FEPG 兼容辅助变量，不得写入 NML，应由 backend 的 workspace/context 管理。

---

## 第 14 章　计算场与端口 {#spec-第-14-章-计算场与端口}

本章定义计算场与场引用、端口的声明与绑定，以及由绑定形成的两类依赖边。

### 14.1　计算场与场引用 {#spec-14-1-计算场与场引用}

**计算场**由 `model` 声明（§11.2），是 NML 中唯一的一等求解对象：每个计算场挂载一个 `algorithm` 与若干公式。

**场引用**写作 `#name`，是 v0.5 起的硬约束：规范层不存在"是场但不带 `#`"的位置。它出现在：

- 公式输入端口声明、调用点的计算场实参与具名计算场键（§14.2、§14.3）；
- algorithm 的计算场端口参数 `#state`（§11.4）；
- 模型层场引用，如 `unknown(#u)`、`write(unod(#state), U)`。

`#` 之后永远是计算场名，不是未知量名也不是变量名：未知量与坐标变量在公式体内直接按名字读取（§8.2）。

### 14.2　端口声明 {#spec-14-2-端口声明}

```nml
formula selheat(#mechanical(u, v), #thermal(tn))
  ...
end
```


| 位置   | 角色    | 写法                       | 含义                    |
| ---- | ----- | ------------------------ | --------------------- |
| 端口名  | 场引用   | `#mechanical`、`#thermal` | 绑定到具体计算场，类型为场         |
| 端口参数 | 场内未知量 | `u`、`v`、`tn`（不带 `#`）     | 该计算场内的未知量分量，公式体内可直接读取 |

`#` 是场引用的硬约束（§8.2）。**端口名必须以 `#` 开头**——不带 `#` 的端口名（`mechanical(u, v)`）是迁移期遗留写法，v0.5 起为非法写法。

### 14.3　位置实参与具名实参 {#spec-14-3-位置实参与具名实参}

```nml
// 按位调用
selheat(#b, #a)

// 具名调用 —— 键与值都带 #
selheat(#mechanical = #b, #thermal = #a)
```

不带 `#` 的键（`selheat(mechanical = #b)`）不合法（端口名硬约束见 §8.2）。键是被绑定的端口名，值是实际计算场。

### 14.4　内联公式 {#spec-14-4-内联公式}

```nml
#c str
  formula(#b(u, v), #a(tn))
    coor(x, y)
    unknown(sxx, syy, sxy)
    material(alpha = 1.0)
    load = alpha * tn * ([sxx] + [syy])
  end
end
```

内联公式 `formula(#b(u, v), #a(tn))` 已符合 §14.2 规则：左边计算场名（`#b`、`#a`）带 `#`，右边分量参数（`u`、`v`、`tn`）不带。

### 14.5　输入边与状态边 {#spec-14-5-输入边与状态边}

公式端口绑定形成 `FormulaInputEdge`，负责驱动公式的场值注入、插值和坐标一致性检查。它不改变 algorithm 中裸 `unod` 的所有权。algorithm 的 `#state = #field` 绑定形成独立的 `AlgorithmStateEdge`，只用于指定 `read/write(unod(#state), ...)` 的状态所属场。

---

## 第 15 章　逻辑域 {#spec-第-15-章-逻辑域}

本章定义 NML 的逻辑数据域及其读写规则。

### 15.1　逻辑域的概念 {#spec-15-1-逻辑域的概念}

逻辑域是 NML 对**数据来源与去向**的抽象分类。它不是文件、不是格式，也不是存储位置：

- `read` / `write(domain, ...)` 的第一个参数必须是逻辑域名；
- 逻辑域只表达"数据属于哪一类"，具体落到什么文件、什么格式、什么内存布局由后端专用规范决定；
- `unod` 与 `mhs` 是持久状态域，**不**访问外部 I/O（§15.2、§15.3）；其余域可以对应外部 I/O，但规范不要求它们一定对应。

GiD、VTK、文本文件等具体格式都属于后端绑定，不属于核心语法。

### 15.2　域清单与读写 {#spec-15-2-域清单与读写}

NML 定义如下逻辑数据域：

| 域        | 含义                           |
| -------- | ---------------------------- |
| `sys`    | 系统与分析控制参数                    |
| `mesh`   | 网格拓扑与坐标                      |
| `mat`    | 材料参数                         |
| `bc`     | 边界条件                         |
| `result` | 输出场与派生结果                     |
| `log`    | 诊断输出                         |
| `unod`   | 计算场局部持久状态（field state）       |
| `mhs`    | 材料历史持久状态（v0.5 新增；单元 × 积分点槽位） |

```nml
read(mesh)
read(mat, k, rho)
read(bc(#a), u, v)
write(result)
read(unod, U)
write(unod, U)
read(mhs, str)
write(mhs, str)
```

`unod` 可带计算场选择器：

```nml
read(unod(self), U1, DU)   // 当前计算场；与 read(unod, ...) 等价
write(unod(#state), U)     // algorithm 的 #state 计算场端口
```

`unod` 是**抽象持久场状态域**，不是外部 I/O：`read`/`write(unod, ...)` 不访问文件系统。NML 只规定两条语义——裸 `unod` 是当前计算场的状态，`unod(#port)` 是具名计算场端口的状态。具体映射由后端专用规范决定。

`mhs` 是**抽象材料历史持久域**，也不是外部 I/O：`read(mhs, str)` / `write(mhs, str)` 不访问文件系统。它具体映射到什么存储形态由后端专用规范决定（Fortran 后端的指针 + 共享存储、C 后端的堆指针等）。

除 `self` 外，计算场选择器必须是当前 algorithm 声明的 `#port` 参数，且 model 计算场头必须提供同名 `port = #field` 绑定；未绑定是静态错误。

GiD、VTK、文本文件等具体格式都属于后端绑定，不属于核心语法。

### 15.3　材料历史通道 `mhs` {#spec-15-3-材料历史通道-mhs}

材料历史的 NML 表达只有三样：普通变量声明 + `read` / `write` 通道 + 逻辑域 `mhs`。`matstate` 关键字在 v0.5 起**退役**；`initstr` / `readstr` / `writestr` 不从原模板迁移到 NML。

以 `sep`（应力恢复）公式为例：

```nml
formula sep(#mechanical(un, vn))
  array(str(4))         // str 是：普通局部工作向量，与其它变量无区别
  ...
  read(mhs, str)        // 拷入：当前积分点槽位 → str
  write(mhs, str)       // 拷出：str → 槽位（dep 族不调它）
```

后端从这三样推出**全部**存储事务：

| 后端要生成的  | 从哪推出                                                     |
| ------- | -------------------------------------------------------- |
| 槽位宽度 m  | `read` / `write` 实参的声明形状（`str(4)` → m = 4）               |
| 存储总量    | `nelem × ngaus × m`，核循环结构（装配期已知）                         |
| 分配与释放   | 长度非生成期常量 → 动态分配与释放；分配时清零（等价于 time 门首步清零）                 |
| 存储形态与命名 | 后端惯例（Fortran 指针 + 共享存储、C 堆指针；`inelm<el` 是后端命名惯例，不是语言层名字） |
| 共享身份    | element 语境 + 槽位宽度；工作向量名无关紧要（str 只是搬运缓冲）                  |

`mhs` 是**抽象材料历史持久域**，**不是**外部 I/O：`read(mhs, ...)` / `write(mhs, ...)` 不访问文件系统。槽位布局（每积分点 m 个分量）由 `read` / `write` 实参的声明形状给出；存储总量、分配 / 释放、存储形态与命名由后端从域绑定与核循环结构推导。

同一 element 语境下多个公式对 `mhs` 的读写共享同一份存储；只 `read` 不 `write` 的公式（dep 族）不提交。**算法持久状态不进公式层**：它在 algorithm 层用 `name::state` 表达（§13.5），不走 `mhs` 通道。

槽位布局、存储布局与运行时由后端专用规范定义。

### 15.4　逐步本质边界通道 `bc` {#spec-15-4-逐步本质边界通道-bc}

`bc` 是六个基本 I/O 逻辑域之一。除输入边界数据外，model 的 `workflow` 可用既有 `read` / `write` 原语读取并按载荷步更新指定计算场的本质边界分量，无须新增语句或逻辑域：

```nml
read(bc(#a), u, v)
// 在这里由标量、节点向量或二者组合计算新的边界值
write(bc(#a), u, v)
```

形式文法见 [EBNF §9.3](../ebnf.md)。`bc` 后必须紧跟场选择器，`#a` 是当前 model 中已声明的计算场；`read(bc, u)`、`read(bc(a), u)` 和 `read(bc(#a))` 均不合法。逗号后的分量列表非空，每个分量必须是该场的自由度名，且同一语句内不得重复。多个分量在一条语句中绑定；不同语句可选择不同场和不同分量，语言不规定场数量上限。

两条语句的数据方向不同：

- `read(bc(#a), u, v)` 从**不可变的输入边界快照**读取 `#a` 的 `u`、`v` 分量，并将它们绑定为后续 workflow 表达式可使用的节点向量。快照保存问题输入给出的边界基值；此前的 `write(bc(...), ...)` 不改变它，再次 `read` 也不会读到上次写入后的值。
- `write(bc(#a), u, v)` 把这些分量的当前节点向量写入**当前求解步的工作边界值**（FEPG 运行时的 `ubf`），供后续求解使用。它只更新当前工作边界，不改写输入快照或输入文件，也不隐含按时间或载荷步缩放。

因此，卸载和再加载应每次从快照重新读取基值，再计算目标值，而不是在上一步已写入的边界上累乘。例如：

```nml
workflow
  bft
  read(bc(#a), u, v)
  if it == 1
    factor = 0.5
  else
    factor = 1.0
  end
  u = u * factor
  v = 0.0
  write(bc(#a), u, v)
  nimp(#a)
end
```

对每个 `(场, 分量)`，`write` 前必须存在按控制流可证明会执行的 `read`；只出现在可能不执行的分支或可能零次执行的循环中的 `read` 不构成保证。`read` 和 `write` 可在 model `workflow` 的控制流子体中使用；当前实现不支持把这类语句放入可复用 `workflow` 资源。

该语法只有一个语言语义和一套共同 AST/IR 下译契约。C 与 Fortran 后端只能在最终代码发射和运行时接口封装上不同，不得分别改变快照来源、分量绑定或写入时机。

---
