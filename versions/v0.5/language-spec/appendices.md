---
id: v0.5-language-spec-appendices
title: NML语言规范 · 附录
status: draft
nml_version: '0.5'
updated: '2026-09-15'
canonical: /v0.5/language-spec/appendices/
translation: false
---

# NML语言规范 · 附录（v0.5-draft）

## 附录 A　弃用与兼容写法对照表 {#spec-附录-a-弃用与兼容写法对照表}

本附录只列"旧写法 → 规范形式"；具体迁移步骤见 迁移指南 v0.5-draft（筹备中）。

| 弃用 / 旧草案                            | 规范形式                                                                      |
| ----------------------------------- | ------------------------------------------------------------------------- |
| `disp(u)`                           | `unknown(u)`                                                              |
| `integ(g2)`（公式层）                    | `quadrature(g2)` / `quad(g2)`                                             |
| `mate(k, rho)` 表示固定参数               | `parameter(k, rho)` 或 `material(k, rho)` 视语义                              |
| `coef(gx, gy)` 作为几何坐标               | `coordinate(r, z, source = parent)`                                       |
| `coef(un)` 作为当前场采样                  | `sample(un <- u, layer = iterate)`                                        |
| `coef(un, vn)` 作为外部耦合场              | 公式端口 `formula f(#a(u, v))` + 调用 `f(#b)`                                   |
| `boundary = true`                   | `domain = boundary`                                                       |
| `formula selheat(mechanical(t))`    | `formula selheat(#mechanical(t))`                                         |
| `selheat(mechanical = #temp)`       | `selheat(#mechanical = #temp)`                                            |
| `e(1, 2)`                           | `e[1, 2]`                                                                 |
| `value(#field.u)`                   | 公式输入端口加调用处计算场实参                                                           |
| `dot(a, b)`                         | `[a; b]`                                                                  |
| `a(i, j)`                           | `a[i, j]`                                                                 |
| 裸写的 `d3hc-afi` 资源名                  | `ref("d3hc-afi")` 或改名后的资源                                                 |
| model 中的 `coor(xy)`                 | `coor = xy`                                                               |
| `#b str <- #a`                      | 在公式中声明 `port(...)`，并在调用处写 `formula_name(#a)` 或 `formula_name(#port = #a)` |
| `algorithm exp(state::field)`       | `algorithm exp(#state)`                                                   |
| `model` 体下直接写场声明 `#a ell … end`     | 统一包进 `field` … `end` 块（§11.2.1）                                           |
| `formula_name()`、`algorithm_name()` | 无参数时直接写 `formula_name`、`algorithm_name`；function 不适用此省略规则                 |
| `matstate(str(3))`                  | `array(str(3))` + `read/write(mhs, str)`                                  |
| `persistent(inelm(...))`            | 不引入；存储细节由 backend 决定                                                      |
| `name::state = 1.0`                 | 保留不变（**现行规范**，不是弃用项）                                                      |
| `$name(...)` 的注册表与 effect 校验        | 取消（v0.4.2 起）；`$` 是目标语言黑盒                                                  |

## 附录 B　完整 EBNF 入口 {#spec-附录-b-完整-ebnf-入口}

完整 EBNF 见独立的 [NML EBNF 规范 v0.5-draft](../ebnf.md)。

| 找什么                                          | 去哪                                                                                |
| -------------------------------------------- | --------------------------------------------------------------------------------- |
| 核心语言 EBNF（顶层资源、语句、表达式、类型、词法）                 | [EBNF §3-§14](../ebnf.md)                                             |
| 扩展资源 EBNF（保留槽位） | [EBNF §15](../ebnf.md)                                                |
| 语义约束（formula 纯净性、资源解析、调用 / 索引分离、导数糖衣）        | 本规范前面各章                                                                           |
