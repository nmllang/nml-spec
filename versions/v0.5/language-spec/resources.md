---
id: v0.5-language-spec-resources
title: NML语言规范 · 资源声明与扩展点
status: draft
nml_version: '0.5'
updated: '2026-09-15'
canonical: /v0.5/language-spec/resources/
translation: false
---

# NML语言规范 · 资源声明与扩展点（v0.5-draft）

## 第 11 章　资源声明 {#spec-第-11-章-资源声明}

本章定义顶层资源的声明语法与语义：四类**领域资源**（`model` / `formula` / `algorithm` / `workflow`）与**通用程序单位** `function`。`function` 不是领域资源——它是供各类资源调用的通用可复用计算（§11.6）。专用规范扩展的资源种类见第 12 章。

### 11.1　资源的通用结构 {#spec-11-1-资源的通用结构}

所有顶层资源共用一个形状：

```nml
<种类> <名字> [( 形参 )] [: 种类标签]
  项
  ...
end
```

- 种类关键字（`model` / `formula` / `algorithm` / `workflow` / `function`）决定体内允许出现哪些项。
- 名字是限定名（§7.1）。
- 块由 `end` 显式闭合，换行作为项分隔符（§3.3）。
- 无参数时写资源名而不写空括号：`selheat` 不写作 `selheat()`。此省略规则对 `function` 不适用（附录 A）。

产生式见 [EBNF §4](../ebnf.md)；专用规范引入的额外种类见 §12。

### 11.2　`model` {#spec-11-2-model}

```ebnf
model_decl = "model" ident nl { model_item nl } "end" ;
model_item = attr_assign | field_block | model_workflow_block | legacy_bare_field_decl ;
field_block = "field" nl { field_decl nl } "end" ;
```

model 属性：

| 属性                        | 含义                         |
| ------------------------- | -------------------------- |
| `coor = xy`               | 坐标系枚举                      |
| `elem = q4`               | 默认单元类型                     |
| `quad = g2`               | 默认积分规则                     |
| `essential = eliminate`   | 本质边界策略                     |
| `lumped = true` / `false` | 模型级质量矩阵集中（与 algorithm 级同义） |

这四项都会改变离散系统本身：`coor` 决定几何映射与导数定义，`elem` 决定近似空间，`quad` 决定积分结果，`essential` 决定约束如何进入代数系统。**因此后端不得自行选择或替换它们。** `elem` 与 `quad` 的取值来自标准库资源注册表；建模者只写逻辑名，不写资源定义（**核心子集**）。

`coor(xy)`、`elem(q4)` 这类调用式写法是 model 里的弃用兼容语法，规范形式见 [EBNF §4](../ebnf.md) 的 `canonical_field_head`。

#### 11.2.1 计算场声明 {#spec-11-2-1-计算场声明}

计算场声明写在 `model` 体内的 `field` 块里（产生式见 [EBNF §4.1](../ebnf.md)）：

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
    #b str
      selheat(#a)
    end
  end

  workflow
    imp(#a)
  end
end
```

`field` 块的三条约束：

1. 一个 `model` **至多一个** `field` 块；
2. 模型有多个场时，所有场声明都写进同一个 `field` 块，不得分成多块，也不得散落在块外；
3. 模型没有场时整块省略（不写空块）。

把场声明直接写在 `model` 体下、不套 `field` 块，是废弃的兼容写法（文法上的 `legacy_bare_field_decl`）：解析器仍接受，等价于把该声明放进一个隐式 `field` 块，但**新代码不得使用**。

场声明本身采用规范短写：

```nml
#a ell
  heat
end

#b str
  selheat(#a)
end
```

上例是 `field` 块内部的条目片段，外层 `model` 与 `field` 已省略。

无参数的资源声明或调用直接写资源名，不写空括号。计算场头中的 algorithm 参数使用 `#` 表示计算场端口；formula 的场间输入在 formula 声明中命名，并在调用处绑定实际计算场。计算场依赖由这些绑定形成，不得根据计算场名称或依赖列表顺序猜测。

旧式 `field algorithm <- dependency` 仅作为兼容语法保留。新源码**不得**同时使用 `<-` 和公式具名输入绑定。

### 11.3　`formula` {#spec-11-3-formula}

```ebnf
formula_decl = "formula" qualified_name [ "(" [ formula_port_list ] ")" ] [ ":" formula_kind ] nl { formula_item nl } "end" ;

formula_kind    = "domain" | "boundary" | "interface" | "source" ;
formula_port_list = formula_port { "," formula_port } ;
formula_port    = field_ref "(" ident_list ")" ;

formula_item =
    coor_decl
  | unknown_stmt
  | material_stmt
  | parameter_stmt
  | runtime_stmt
  | sample_stmt
  | quadrature_stmt
  | array_stmt
  | weak_stmt
  | proj_stmt
  | elem_over
  | integ_over
  | decl_stmt
  | assignment
  | control_stmt
  | external_call_stmt ;
```

如果省略类型，默认就是 `domain`。

formula 允许的条目（v0.5 后）：

| 形式                                   | 含义                                      |
| ------------------------------------ | --------------------------------------- |
| `coor(x, y)`                         | 局部坐标变量                                  |
| `unknown(u, v)`                      | 该公式要求解的未知量（v0.4.2 写作 `disp`，v0.5 退役为别名） |
| `material(k, rho = 1.0)`             | 材料参数及其可选默认值                             |
| `parameter(alfa = 1.0e-5)`           | 模型或公式的固定数值参数                            |
| `runtime(time, dt)`                  | 求解器提供的动态量                               |
| `sample(un <- u, layer = iterate)`   | 当前场的离散采样                                |
| `quadrature(gauss.g2)` / `quad(g2)`  | 局部积分覆盖                                  |
| `array(d(2,2), rq(2,2))`             | 单次单元调用内的局部临时数组                          |
| `elem(q1 -> p)`                      | 针对某个未知量的局部单元覆盖                          |
| `integ(g2)`                          | 退役别名，等同上一行；新代码写 `quad(g2)`              |
| `proj(a_p <- p)`                     | 投影辅助量                                   |
| `mass/damp/stif/load = expr`         | 贡献槽位                                    |
| `x = expr`                           | 局部赋值                                    |
| `if/for/while/repeat/match/with`     | 控制流（见 §9.3 的 effect 限制）                 |
| `read(mhs, str)` / `write(mhs, str)` | 材料历史通道（v0.5 新增）                         |

formula 的语句集合是与 §9.1 共享 `statement` 基础的一个子集：控制流与赋值是**共享**能力，`weak_stmt`、`proj_stmt`、`elem/quad` 覆盖是公式私有语句。参见 §9.2 的允许表。

#### 11.3.1 公式计算场端口、调用与内联公式 {#spec-11-3-1-公式计算场端口-调用与内联公式}

可复用公式需要从其他场读取未知量时，必须声明具名输入端口。**端口名是场引用，必须以 `#` 开头**；端口参数是场内未知量，**不**带 `#`：

```nml
formula selheat(#mechanical(u, v), #thermal(tn))
  coor(x, y)
  unknown(sxx, syy, sxy)
  material(alpha = 1.0)
  stif = [sxx; u/x] + [syy; v/y]
  load = alpha * tn * ([sxx] + [syy])
end
```

调用时，位置计算场实参按端口声明顺序绑定；调用点不重复书写变量名。**调用点计算场实参必须带 `#`**：

```nml
#c str
  selheat(#b, #a)
end
```

位置调用与具名调用均合法。具名调用点的**键**是端口名（即场引用），**键与值都带 `#`**：

```nml
#c str
  selheat(
    #mechanical = #b,
    #thermal = #a
  )
end
```

不带 `#` 的键（`selheat(mechanical = #b)`）是不合法写法。理由是同一个名字在语言中只有一种写法：`#mechanical` 在声明位置、具名键位置指的是同一个端口（场槽位），如果键位可以省 `#`，读者就无法从字面区分"端口名"与"某个普通具名参数"。

内联公式 `formula(#b(u, v), #a(tn))` 已符合此规则：左边计算场名（`#b`、`#a`）带 `#`，右边分量参数（`u`、`v`、`tn`）不带。

调用点的计算场实参（`#a`、`#b`）、具名键（`#mechanical`）和模型 / 算法中的场引用（`unknown(#u)`、`#state = #a`）使用同一套 `#` 约定；这些合起来覆盖了 NML 规范层中所有场引用。**规范层不存在任何"是场但不带 `#`"的位置。**

#### 11.3.2 边界公式 {#spec-11-3-2-边界公式}

边界公式写为 `formula name: boundary`。边界公式通常应显式写 `unknown(...)`。如果省略，只有在所挂载场的未知量唯一时，lowerer 才可以继承；否则继承语义不明确，该公式位置非法。

边界公式的几何坐标声明必须保留：它声明边界积分域自身的参数坐标，决定局部核的坐标维数；`source = parent` 的父单元物理坐标是在其之上的**追加**声明，不取代局部坐标（详见 §13.2）。

#### 11.3.3 内联公式 {#spec-11-3-3-内联公式}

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

`#b(u, v)` 表示内联公式中的 `u`、`v` 来自计算场 `#b`；`#a(tn)` 同理。内联公式不另设端口名称，也不存在"定义后再调用"的第二层关系。

### 11.4　`algorithm` {#spec-11-4-algorithm}

```ebnf
algorithm_decl = "algorithm" ident [ "(" [ algorithm_param_list ] ")" ] nl { algorithm_item nl } "end" ;
algorithm_item =
    decl_stmt
  | attr_assign
  | initial_stmt
  | precompute_block
  | equation_block
  | solution_block
  | control_stmt
  | external_call_stmt ;
```


algorithm 描述的是计算场局部的装配与解更新，不能调用 workflow 调度原语，例如 `start(...)` 或 `solve(...)`——调度在 algorithm 层是禁区。

algorithm 属性：

| 属性       | 取值                    | 含义                     |
| -------- | --------------------- | ---------------------- |
| `lumped` | `true` / `false`      | 质量矩阵是否集中               |
| `domain` | `volume` / `boundary` | 参与装配的域类型（v0.5 引入；详见下文） |

**`lumped`**：质量矩阵是否集中。`true` = 一致质量行求和并成对角（集中质量，默认）；`false` = 一致质量。两种取值给出不同的离散结果，不是可省略的实现细节。

**`domain`**（v0.5 引入）：参与单元或边界装配的 algorithm 必须显式写 `domain = volume | boundary`。省略时默认 `volume`；需要边界装配时必须显式写 `domain = boundary`。只负责状态更新、线性代数操作或 workflow 调度的 algorithm 不需要写 `domain`，也不获得一个虚假的积分域。实现不得用算法名、计算场名或固定名单推断边界域。

legacy FEPG 的 `@nbde` 标记与 v0.4.2 引入的 `[legacy.fepg-bridge] algorithm_marker_boundary` 桥接键属于 **FEPG 后端专用规范**，不是 NML 语言构造。v0.5 之后算法层的边界语义只由 `domain = boundary` 表达；后端如何把它落到 `@nbde` 或其它标记，由后端专用规范规定。

`precompute ... end` 用来定义可被 `equation` 和 `solution` 共享的预计算块。其重算周期是**每次 `solve(#f)` 调用**（非线性的每一轮迭代都重算）。预计算块的语义不允许侧效应（I/O、外部过程、计算场状态写），违反后该块位置非法。

#### 11.4.1 计算场端口与 `unod` {#spec-11-4-1-计算场端口与-unod}

`read(unod, ...)` 和 `write(unod, ...)` 作用于计算场局部的持久状态，不是外部文件 I/O。`unod` 是 NML 的抽象持久场状态域名称；NML 只规定它的抽象语义，具体映射由后端专用规范决定：

```nml
read(unod, U)
write(unod, U)
```

裸 `unod` 等价于 `unod(self)`：读写当前计算场自己的节点状态。公式输入绑定不改变这个默认所有权。

跨计算场更新必须由 algorithm 声明具名场端口，并在模型中中声明绑定：

```nml
algorithm exp(#state)
  solution W
    read(unod(#state), u)
    u = u + W
    write(unod(#state), u)
  end
end

model cbs
  field
    #b exp(#state = #a)
      nscbs
    end
  end
end
```

`#state = #a` 建立一条 `AlgorithmStateEdge`，后端将 `unod(#state)` 绑定到 `#a` 的状态缓冲区。实现不得根据 algorithm 名称或依赖列表的位置猜测 `unod` 的所属场。`self` 和 `#state` 都不是**计算场名**——`self` 是 algorithm 上下文选择器，`#state` 是具名场端口。该边与公式调用形成的 `FormulaInputEdge` 分开记录；两类边的并集才用于调度拓扑排序。

#### 11.4.2 algorithm 级 `coef` {#spec-11-4-2-algorithm-级-coef}

algorithm 中的 `coef(...)` 与公式中的 `coef(...)` 不是同一种语义，不能按公式端口、`sample` 或 `coordinate` 的规则迁移。v0.5 重定义 algorithm 级 `coef` 为**纯粹的单元核通道声明**：

- `coef(X)` 的唯一含义：X（必须是本 algorithm 经 `read(unod, ...)` 读入的量或本算法 solution 段的求解输出）按节点散射进单元子程序的 `coef` 实参。它不是材料参数、坐标，也不是单元积分点上的场采样声明。
- `coef(X)` **不再隐含**读取。每个 `coef(X)` 必须有覆盖 X 的显式 `read(unod, ...)`（或 X 是 solution 段的求解输出）。只写 `coef` 不写 read 仍是迁移错误。

例如，以下 legacy 公式：

```text
COEF U
equation
  READ(S, unod) U
```

应迁移为（`coef` 保留为通道声明，读取显式化）：

```nml
coef(u)
equation
  read(unod, U)
  ...
end
```

algorithm 级 `coef` 的迁移必须逐个对照 `.sch` 的 `READ`、`WRITE`、`、V` 与公式使用关系，不能仅凭变量名删除或补写；判依据**公式侧是否存在公式级 coef 需求**，而不是 `.sch` 是否残留 `COEF`。

### 11.5　`workflow` {#spec-11-5-workflow}

```ebnf
workflow_decl = "workflow" ident [ "(" [ workflow_param_list ] ")" ] nl { workflow_item nl } "end" ;
workflow_item =
    workflow_call
  | start_stmt
  | solve_stmt
  | io_stmt
  | log_stmt
  | assignment
  | control_stmt ;
```

workflow 描述调度、时间推进、非线性循环和多场顺序：

```nml
workflow cbs(#a, #b)
  start(#a)
  solve(#a)
  with dt = dt / 10
    for i in 1:10
      solve(#b, method = exp, dep = #a)
    end
  end
end
```

`start(#a)` 用于初始化场运行状态。`solve(#a, ...)` 用于执行一次求解或更新。第一个位置参数必须是场符号。
两个原语的完整语义见 §11.5.1–§11.5.5。

#### 11.5.1 调度原语的共同约束 {#spec-11-5-1-调度原语的共同约束}

`start` 与 `solve` 是 **workflow 层的调度原语**，只出现在 `workflow` 资源体与 `model` 内嵌的 `workflow` 块中（[§9.2](expressions.md#spec-9-2-位置-语句类型允许表)）。`formula` 体内不得出现调度调用；`algorithm` 体同样不得调用调度原语——算法描述的是计算场局部的装配与解更新，调度在算法层是禁区（[§11.4](#spec-11-4-algorithm)）。`function` 体的文法不含这两个原语。

两个原语共用同一条调用形状：

```ebnf
start_stmt = "start" "(" field_name [ "," named_arg_list ] ")" ;
solve_stmt = "solve" "(" field_name [ "," named_arg_list ] ")" ;
```

- **位置实参恰好一个**：第一个位置实参必须是计算场引用 `#name`，它是被调度的**目标场**。其余位置实参不被消费，不得书写。
- **目标场必须是本 workflow 的场形参**：在顶层 `workflow` 资源中，实参由调用点按形参位置绑定（§14.3），因此目标场只能引用本 workflow 的场形参；引用形参之外的场不合法。
- **具名实参的键集合由 [§11.5.2](#spec-11-5-2-start-建立计算场的运行状态) / [§11.5.3](#spec-11-5-3-solve-执行一次求解或更新) 规定**，文法（[EBNF 第 7 章](../ebnf.md)）只约束形状，不约束键集合。键名按规范小写书写。
- **解析期不校验具名键**：未知键、重复键与键值形态都在下译期判定。

#### 11.5.2 `start`：建立计算场的运行状态 {#spec-11-5-2-start-建立计算场的运行状态}

```nml
// workflow exp — legacy: maclib #exp
// 显式求解: STARTexp a / SOLVexp a %1
// legacy a 是目标场, %1 是依赖源场.
workflow exp(#target, #dep)
  start(#target, method = exp)
  solve(#target, method = exp, dep = #dep)
end
```

（`D:\fel\workflow\exp.nml`，逐字引用。）

`start(#f)` 把计算场 `#f` 的**运行状态**建立起来：自由度与编号、单元表、装配所需的矩阵与右端缓冲，以及该场的初始条件层。它只发起"把这个场初始化到初始状态"这个动作。

- **`start` 只接受一个具名键 `method`**（语义见 [§11.5.3](#spec-11-5-3-solve-执行一次求解或更新) 第 1 条），其余具名键不得书写。
- **初值不是 `start` 的参数**：初始条件层由该场所挂 `algorithm` 顶层的 `initial(...)` 声明（其变量个数即初始条件层数），实际初值来自项目输入。
- **`start` 不是 `solve` 的前置条件**：没有可建立的初始状态的场（应力恢复、显式推进的依赖场等派生场）可以只 `solve` 不 `start`，见 [§11.5.4](#spec-11-5-4-段归属-书写顺序与重复)。

#### 11.5.3 `solve`：执行一次求解或更新 {#spec-11-5-3-solve-执行一次求解或更新}

```nml
// workflow implm — legacy: maclib #implm
// 隐式 Lagrange 乘子: 显式 LM 更新 a, 时间推进, 隐式解 b (依赖 a)
// explm 算法文件待创建(不在 M0a 范围)
workflow implm(#a, #b)
  runtime(time, dt)
  start(#a, method = explm)
  solve(#a, method = explm)
  time = time + dt
  solve(#b, dep = #a)
end
```

（`D:\fel\workflow\implm.nml`，逐字引用；最后一条 `solve` 省略 `method`，且 `#b` 只有 `solve` 没有 `start`。）

`solve(#f, ...)` 对计算场 `#f` 执行**一次**求解或更新。一次调用的语义步骤是：

1. 读取依赖场与本场当前状态；
2. 重算该场 `algorithm` 的 `precompute` 块（重算周期是每次 `solve(#f)` 调用，[§11.4](#spec-11-4-algorithm)）；
3. 形成并求解离散方程（公式贡献按 [§10.2](expressions.md#spec-10-2-装配顺序与求值时机) 装配）；
4. 由 `algorithm` 的 `solution` 段更新状态。

具名键：

| 键 | 值 | 含义 |
|---|---|---|
| `method` | 裸标识符 | 本次调用选用的调度命令 |
| `dep` | 场引用 | 本次调用的第一个依赖源场 |
| `dep2` | 场引用 | 本次调用的第二个依赖源场，只在该 `method` 需要两个依赖实参时合法 |
| 其余 | 整数字面量 | 由后端命令目录为该 `method` 声明的具名整数实参 |

1. **`method`**：选择本次调用使用的**调度命令**，取值域由后端专用规范规定；省略时取该调用形态的默认条目。`method` **不改变**计算场在 `model` 中绑定的算法——场头算法仍决定该场的装配与核生成，`method` 只决定这一次调度用哪条命令。两者不同名是合法的（`D:\fel\models\cgm.nml` 的 `#a nell` 配 `method = cgm`），实现不得据此推断端口绑定或依赖关系。`method` 的值必须是裸标识符，写成字符串字面量或其它表达式形式不合法。

   取值规则：

   - **取值域不在语言层枚举**：合法取值是后端命令目录中该调用形态（`start` 或 `solve`）登记的条目名，由后端专用规范列出。未登记的组合是硬错误。
   - **省略 `method` 是取默认条目的唯一写法**：`default` 是保留字，`method = default` 在解析期即被拒绝；要显式写出只能依靠取值的大小写折叠（见下条），新代码一律省略。
   - **取值按大小写折叠匹配**：`method = STR` 与 `method = str` 命中同一条目；**具名键名本身必须小写**，`Method = str` 不被识别为 `method`（见 [§11.5.5](#spec-11-5-5-诊断) 的静默降级说明）。
   - **条目状态影响可运行性**：目录条目区分已落地与占位两类，占位条目能通过下译但只生成占位产物、运行期才报错。语言层不规定状态语义，由后端专用规范声明。
2. **`dep` / `dep2`**：显式声明本次调用的依赖源场。`dep` 必须与 `model` 中该场的端口 / 状态绑定一致（例如 `#b exp(#state = #a)` 对应 `solve(#b, method = exp, dep = #a)`）。未知键、重复键、该 `method` 不接受的键一律是硬错误。

```nml
// workflow cgm — D4b explicit chain: SOLVcgm primary fine1 fine2,
// fcgm transfer back to the default/coarse grid, then stress projection.
// The caller must declare fine1/fine2 on the same non-default mesh and
// primary on the default mesh. Iteration is expressed by the caller's loop.
workflow cgm(#primary, #fine1, #fine2, #stress)
  start(#primary)
  start(#fine1)
  start(#fine2)
  solve(#primary, method = cgm, dep = #fine1, dep2 = #fine2)
  solve(#fine1, method = fcgm, dep = #primary, act = 0)
  solve(#fine2, method = fcgm, dep = #primary, act = 1)
  solve(#stress, method = str, dep = #primary)
end
```

（`D:\fel\workflow\cgm.nml`，逐字引用：`dep2` 是第二个依赖实参，`act` 是后端命令目录为 `method = fcgm` 声明的具名整数实参，`#stress` 只有 `solve` 没有 `start`。）

3. **具名整数实参**：由后端命令目录为该 `method` 声明，必须是**整数字面量**且必须给全；目录未声明的整数键不得书写。

`solve` **不接受** `dt`、`time`、`tolerance` 之类描述数值策略的具名参数：时间步长经 `runtime` 变量传递（[§13.4](domain.md#spec-13-4-runtime)），容差与迭代上限属于算法与后端配置。这条限制把"数值策略"留在算法层，把"调用几次"留在流程层。

#### 11.5.4 段归属、书写顺序与重复 {#spec-11-5-4-段归属-书写顺序与重复}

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

（`D:\fel\workflow\nimp.nml`，逐字引用：同一场在循环内被多次 `solve`。）

- **段归属由原语种类决定，不由书写位置决定**：`start` 建立的运行状态属于**初始化**，在时间推进开始之前完成且只执行一次；`solve` 属于**循环体**，参与时间推进。把 `start` 写在 `solve` 之后、或者写进 `for` / `while` 体内，都不改变这一点——它不会随循环重复执行。具体段位由后端专用规范规定。
- **同段内按书写顺序执行**：workflow 体是过程语句序列，同一段内的 `start` 之间、`solve` 之间按书写顺序执行。[§10.2](expressions.md#spec-10-2-装配顺序与求值时机)「依赖只来自绑定，不来自书写顺序」约束的是 `model` 声明层的场间依赖推导（拓扑排序），不约束 workflow 语句的执行顺序；两者不得互相推导。
- **依赖先行**：`dep` / `dep2` 声明的依赖场必须在同一执行路径上先于本场被求解；依赖场在所有路径上都未先行求解是硬错误。
- **不要求 `start` 先于 `solve`**，也不得因为某场缺少 `start` 而报错。同一场多次 `start`、多次 `solve` 都合法——后者是非线性迭代与子步的常态。
- **派生场必须显式调度**：只 `solve` 不 `start` 的场，其状态由所依赖场的求解结果经 `solution` 段更新得到。实现不得根据场名、算法名或依赖关系自动插入调度。

#### 11.5.5 诊断 {#spec-11-5-5-诊断}

| 违规 | 处置 |
|---|---|
| `formula` 体内出现 `start` / `solve` / `workflow` 调用 | 硬错误 `E-FORMULA-SCHEDULING` |
| `algorithm` 体内调用调度原语 | 硬错误 `E-ALGO-SCHED` |
| `dep` 与 `model` 中该场的端口 / 状态绑定不一致 | 硬错误 `E-DEP-MISMATCH` |
| 依赖场在所有路径上都未先行求解 | 硬错误 `E-DEP-ORDER` |
| 目标场不是本 workflow 的场形参 | 硬错误 |
| 未知 / 重复 / 该 `method` 不接受的具名键 | 硬错误，码名由后端专用规范规定 |
| 未知 `(调用, method)` 组合 | 硬错误，码名由后端专用规范规定 |
| 目录声明的整数实参缺失 / 重复 / 非整数字面量 / 越界 | 硬错误，码名由后端专用规范规定 |

上述要求的实现现状（哪些码已落地、哪些仍缺，以及已知的静默降级）由实现契约 §2.1 照实记录。

单场 model 的 workflow 调用可以省略场参数。多场 model 省略时必须报歧义错误。

`with name = expr ... end` 用来临时覆盖 `dt` 或 `itnmax` 之类的运行时值，并在块退出时恢复。`with` 块作用于 `runtime` 变量（§13.4）时，workflow 可写、formula/algorithm 仍只读。

### 11.6　`function` {#spec-11-6-function}

```ebnf
function_decl = "function" qualified_name "(" [ function_param_list ] ")" [ type_annot ] nl { function_item nl } "end" ;
function_item =
    coor_decl
  | decl_stmt
  | assignment
  | control_stmt
  | io_stmt
  | log_stmt
  | return_stmt
  | call_stmt
  | external_call_stmt ;
```

function 是可复用的顶层资源。一个文件中可以放多个 function。function 名字是逻辑名，文件路径只决定扫描范围，不决定命名空间。

function 头部形参必须显式 `::type` 标注（§5.5），返回类型可显式 `::type`（写在 `)` 之后）也可由 `return expr` 推断。

示例：

```nml
function grad.xy(u ::real) ::ten(1)
  coor(x, y)
  return ten(u/x, u/y)
end
```

function 可以没有返回值，也可以有一个或多个返回值。表达式位置调用必须有返回值；语句位置调用可以没有返回值。

**statement 位置的非 `external` 库调用**（v0.5 新增）：若解析到的函数**无返回值**，则把函数体按源码顺序内联进单元子程序前导（清零之后、`do igaus` 之前）。空体 → 内联零行。函数名上的坐标后缀（`rz`/`xy`/…）只是名字，不参与任何判定；一切零返回的库库函数都走同一条通路。

```nml
function singular.rz()
  coor(r, z)
  r0 = 0.0
  for i in 1:nnode
    r0 = r0 + r[i]
  end
  r0 = r0*1.0e-3/nnode
  for i in 1:nnode
    if r[i] < r0
      r[i] = r0
    end
  end
end
```

节点坐标索引 `r[i]`：§8.6 的方括号索引施于坐标名时，表示**节点坐标数组**的第 `i` 个分量，与裸坐标（积分点标量）是两个不同的量。轴号按函数自身 `coor(...)` 声明的位置现算，不硬编码（`calculus.s` 的 `coor(r)` → 轴 1 是 r；`calculus.so` 的 `coor(s, o)` → 轴 1 是 s）。Fortran 后端发射为 `coorr(轴号, i)`。

**前导白名单（封闭）**：前导里没有积分点标量，函数体只许引用 `nnode`、`coorr`（经 `r[i]` 翻译）与体内自赋的临时量（`r0`、`i`）。**裸坐标读**（前导里尚未赋值）、**裸坐标写**（`vol = r` 这类，读不到下游）、**非坐标量的下标访问**、**带实参的 statement 调用**——全部是硬错误；statement 调用解析到未调用、或零返回函数用在值位置（`x = singular.rz()`），同样硬错误。任何一路都不许静默成功。

function 的 effect 由体内容**推断**，没有 `effect = ...` 声明语法：

| effect                       | 触发条件                         |
| ---------------------------- | ---------------------------- |
| `pure`                       | 只有局部赋值、控制流和 return           |
| `reads_io`                   | 出现 `read(...)`               |
| `writes_io`                  | 出现 `write(...)`              |
| `logs`                       | 出现 `log(...)`                |
| `state_read` / `state_write` | 出现 `read/write(unod, ...)`   |
| `mutates_context`            | 写入 `coord(...)` 之类上下文变量      |
| `geometry`                   | 写入 `r[i]` 形式的节点坐标下标（v0.5 新增） |

effect 推断的**唯一用途**是判断某个 function 能否在公式中调用：出现 `read/write/log` 的 function 在公式中不可用。它是 NML **自己能看见**的语句（§15 的逻辑域 I/O）的推论，不涉及外部符号。

**`$name(...)` 不参与 effect 推断。** 它是 NML 之外的符号（§8.9），NML 不知道也不假设它做什么；含 `$name(...)` 的 function 的 effect 只由该 function **其余**语句决定。因此只调用外部过程的 function 仍然是 `pure`，可以在公式的弱形式中调用。

控制流（`if`/`for`/…）**不**产生 effect：它不访问任何资源，只影响求值路径。

---

## 第 12 章　专用规范扩展点 {#spec-第-12-章-专用规范扩展点}

本章定义专用规范扩展的机制：核心语言如何接纳新的资源种类，以及扩展必须满足的约束。

### 12.1　扩展机制 {#spec-12-1-扩展机制}

核心语言的顶层资源共五种（§11）：四类领域资源与通用程序单位 `function`。专用规范引入的新资源种类作为 `top_level` 的新增分支，由该专用规范给出完整产生式。

```ebnf
program      = { top_level } ;

top_level    =
    model_decl
  | formula_decl
  | algorithm_decl
  | workflow_decl
  | function_decl ;
```

任何专用规范扩展都必须满足：

1. 不修改核心语言已有的语法与语义；
2. 新资源种类的名字不得与核心关键字冲突（§4.3）；
3. 扩展的语义可由该专用规范单独定义，不需要改动本规范任何条款。

### 12.2　扩展资源的声明与引用 {#spec-12-2-扩展资源的声明与引用}

扩展资源在核心语言里的地位是**声明与引用**：核心语言只要求它们能被声明、能被按名字引用，不解释其内部结构。

- 搜索链包含 `element/`、`quadrature/` 等目录（§7.2）。
- 建模者只写逻辑名，不写资源定义。

---
