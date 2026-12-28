---
id: v0.5-reference-standard-library
title: 标准库参考
status: draft
nml_version: '0.5'
updated: '2026-09-14'
canonical: /v0.5/reference/standard-library/
translation: false
---

# NML 标准库参考 v0.5-draft

状态：草案
基线：NML v0.5-draft
更新时间：2026-09-14

本文件说明可复用 NML 资源的推荐组织方式，不是所有已实现资源的目录清单。

## 目录 {#spec-目录}

- 第 1 章 资源类型
- 第 2 章 资源搜索链与查找键
- 第 3 章 formula 库布局
- 第 4 章 algorithm 库
- 第 5 章 workflow 库
- 第 6 章 function 库

## 第 1 章 资源类型 {#spec-第-1-章-资源类型}

NML 的标准资源按顶层声明种类分组：

| 类型 | 目录 | 典型来源 |
|---|---|---|
| formula | `formula/**/*.nml` | 从 `.fde/.pde/.cde/.vde/.fbc` 迁移 |
| algorithm | `algorithm/**/*.nml` | 从 `.sch` 迁移 |
| workflow | `workflow/**/*.nml` | 从 `maclib` 迁移 |
| function | `function/**/*.nml` | 从 `pde.lib` 迁移，或作为复用函数 |

目录只决定扫描范围和组织方式，逻辑名仍由文件内部声明决定。

## 第 2 章 资源搜索链与查找键 {#spec-第-2-章-资源搜索链与查找键}

### 2.1 搜索链 {#spec-2-1-搜索链}

资源解析是确定性的：

1. 当前文件中的声明。
2. 项目本地资源目录。
3. 配置路径。
4. `$NML_HOME` 中的资源目录。
5. 内置资源。

同一优先级的重复匹配必须报错。项目资源可以覆盖运行时资源，但覆盖必须留痕、不得只覆盖不记录。

**查找键的大小写不敏感**（[语言规范 §4.6](../language-spec/lexical.md)）：匹配前按 ASCII 小写归一，因此 `Heat` 与 `heat` 是**同一个查找键**——同一优先级下仅大小写不同的两条注册即重复匹配，必须报错，而不是两个可分别解析的资源。资源名的 canonical 仍是小写，大写写法可解析但非规范写法。本条只覆盖资源查找键；标识符（未知量、局部量等）是敏感的，不适用本条。

### 2.2 坐标特化 {#spec-2-2-坐标特化}

资源名可以按坐标特化：

| 文件 | 声明 | 上下文 |
|---|---|---|
| `heat.xy.nml` | `formula heat` | `coor = xy` |
| `heat.rz.nml` | `formula heat` | `coor = rz` |
| `grad.xy.nml` | `function grad.xy` | `coor = xy` |
| `grad.rz.nml` | `function grad.rz` | `coor = rz` |

文件后缀只是注册提示，真正的权威来源是声明本身。如果两者不一致，实现必须诊断。

## 第 3 章 formula 库布局 {#spec-第-3-章-formula-库布局}

formula 资源应按物理域组织，而不是一个 formula 一个目录。

推荐布局：

```text
formula/
  heat/
    heat.xy.nml
    heat.xyz.nml
    hfbc.xy.nml
  elastic/
    del.xy.nml
    sel.xy.nml
    del.xyz.nml
    sel.xyz.nml
  dam/
    dam.xy.nml
    gra.xy.nml
  laplace/
    lapla.xy.nml
  fbc/
    stres.xy.nml
```

formula 的查找键至少是：

```text
(logical_name, coordinate_signature, formula_kind)
```

例如：

```nml
formula heat
  coor(x, y)
  unknown(u)
  // ...
end
```

在 `formula/heat/heat.xy.nml` 中，这会注册成：

```text
logical_name = heat
coord = xy
kind = domain
```

## 第 4 章 algorithm 库 {#spec-第-4-章-algorithm-库}

algorithm 资源定义计算场局部装配和求解更新。推荐命名应当和逻辑流程或旧算法角色一致：

```text
algorithm/
  ell.nml
  ellp.nml
  exp.nml
  nell.nml
  nellp.nml
  newmark.nml
  load.nml
  expcgm.nml
```

示例（`fepg/algorithm/ellp.nml`）：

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
    ...
    write(unod, u1, du, gu)
  end
end
```

algorithm 库可以使用 `precompute`、`read(unod, ...)`、`read/write(mhs, ...)`、`write(unod, ...)`、控制流和受限外部过程调用。无参数算法直接写资源名，例如 `algorithm ell`；需要更新其他计算场时，应声明 `#state` 计算场端口，并由 model 使用 `exp(#state = #a)` 显式绑定，不能依赖计算场名或依赖次序。

## 第 5 章 workflow 库 {#spec-第-5-章-workflow-库}

workflow 资源定义调度：

```text
workflow/
  imp.nml
  nimp.nml
  bft.nml
  cbs.nml
  cbsuc.nml
  str.nml
```

规范的 workflow 参数顺序应跟随场声明顺序，并采用 target-first 的更新约定。例如：

```nml
workflow str(#b, #a)
  solve(#b, dep = #a, method = str)
)
end
```

这与 model 的场声明一致（下面是 `field` 块内的条目片段，外层 `model` 已省略）：

```nml
field
  #b str
    selheat(#a)
  end
end
```

公式声明中的输入端口（例如 `formula selheat(#thermal(t))`）和调用处的计算场实参共同形成 `FormulaInputEdge`。调用可以写成 `selheat(#a)`，也可以写成 `selheat(#thermal = #a)`。计算场内部还可以使用 `formula(#a(t))` 定义私有内联公式；这与 algorithm 的 `#state = #a` 状态边是两种不同关系。

## 第 6 章 function 库 {#spec-第-6-章-function-库}

function 资源取代 `pde.lib` 的宏式 `sub`，也承接可复用的目标无关函数逻辑。

推荐布局：

```text
function/
  pdelib/
    calculus.xy.nml
    calculus.rz.nml
    geometry.nml
    mechanics.nml
```

声明名决定逻辑名：

```nml
function grad.xy(u ::real) ::ten(1)
  coor(x, y)
  return ten(u/x, u/y)
end

function pde.grad.xy(u ::real) ::ten(1)
  coor(x, y)
  return ten(u/x, u/y)
end
```

目录名不会自动变成命名空间。要创建命名空间，必须写进函数声明名里。

### 6.1 函数解析（按坐标后缀） {#spec-6-1-函数解析-按坐标后缀}

对于调用：

```nml
g = grad(u)
```

在 `xy` 上下文中，解析器优先尝试：

1. `grad.xy`
2. `grad`

对于：

```nml
g = pde.grad(u)
```

在 `xy` 上下文中，解析器优先尝试：

1. `pde.grad.xy`
2. `pde.grad`

显式写成 `grad.rz(u)` 时，不能静默改成其他坐标版本；如果与当前上下文不兼容，应发 `E-FUNCTION-COOR-MISMATCH`。

### 6.2 statement 位置的内联前导 {#spec-6-2-statement-位置的内联前导}

零返回值的函数（如 `singular.rz()`）可以在 formula 的 statement 位置被调用，此时函数体按源码顺序内联进单元子程序前导（清零之后、`do igaus` 之前）。空体 → 内联零行。函数名上的坐标后缀（`rz` / `xy` / …）只是名字，不参与任何判定。

详见[编程指南 §17（函数库 `function`）](../programming-guide.md#spec-第-17-章-函数库-function) 与 [语言规范 §11.6](../language-spec/resources.md)。
