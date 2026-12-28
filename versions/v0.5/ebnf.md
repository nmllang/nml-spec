---
id: v0.5-ebnf
title: 词法与语法（EBNF）
status: draft
nml_version: '0.5'
updated: '2026-09-14'
canonical: /v0.5/ebnf/
translation: false
---

# NML EBNF 规范 v0.5-draft

状态：草案
基线：NML v0.5-draft
更新时间：2026-09-14

本文件是 NML v0.5-draft 的**唯一完整 EBNF 引用**。它把语言层与未来专用规范引入的语法扩展放在同一份文法里，避免语法分散在多份文档中时容易出现的"文档说它是 NML 资源、核心语法却无法识别"的不一致。

- **语言层的语义约束、可省略公式、可写性规则**见 [NML 语言规范 v0.5-draft](language-spec/index.md)。

本文档**只**给出表面语法。语义、约束、诊断全部以语言规范为准。

## 目录 {#spec-目录}

- 第 1 章 阅读约定
- 第 2 章 程序结构
- 第 3 章 顶层资源
- 第 4 章 model 与计算场
- 第 5 章 formula
- 第 6 章 algorithm
- 第 7 章 workflow
- 第 8 章 function
- 第 9 章 语句与控制流
- 第 10 章 表达式
- 第 11 章 类型与字面量
- 第 12 章 通用记号
- 第 13 章 I/O 逻辑域
- 第 14 章 词法
- 第 15 章 保留扩展槽位
- 附录 A 本文件与既有规范文档的对应关系
- 附录 B 完整文法

## 第 1 章 阅读约定 {#spec-第-1-章-阅读约定}

### 1.1 EBNF 标记 {#spec-1-1-ebnf-标记}

| 标记 | 含义 |
|---|---|
| `=` | 产生式定义 |
| `\|` | 多选一 |
| `{ ... }` | 零次或多次重复 |
| `[ ... ]` | 零次或一次（可省略）|
| `( ... )` | 分组（仅在 EBNF 内部使用，**不**是 NML 源代码字符）|
| `"..."` | 字面字符串（关键字或符号）|
| `;` | 产生式结束 |
| `(* ... *)` | 行内注释 |

### 1.2 词法层共享 {#spec-1-2-词法层共享}

所有顶层资源与表达式共享同一份词法（关键字、标识符、字面量）。词法定义见 §14。

## 第 2 章 程序结构 {#spec-第-2-章-程序结构}

```ebnf
program = { top_level } ;
```

一个 NML 源文件由零个或多个顶层资源组成。源文件按 UTF-8 编码读取，换行符作为语句分隔符（`nl` 见 §14.5）。

## 第 3 章 顶层资源 {#spec-第-3-章-顶层资源}

```ebnf
top_level =
    model_decl
  | formula_decl
  | algorithm_decl
  | workflow_decl
  | function_decl ;
```

## 第 4 章 model 与计算场 {#spec-第-4-章-model-与计算场}

### 4.1 model {#spec-4-1-model}

```ebnf
model_decl = "model" ident nl { model_item nl } "end" ;
model_item = attr_assign | field_block | model_workflow_block | legacy_bare_field_decl ;
attr_assign = ident "=" expr ;
field_block = "field" nl { field_decl nl } "end" ;
legacy_bare_field_decl = field_decl ;   (* 废弃兼容：等价于隐式 field 块，见本节末 *)
```

`model_workflow_block` 复用 `workflow` 体（见 §8.2），区别仅在于它嵌在 `model` 体内。

`field_block` 是计算场声明的容器，语义约束有三条：

1. 一个 `model` **至多一个** `field` 块；
2. 模型有多个场时，**所有**场声明都必须写进同一个 `field` 块；
3. 模型没有场时，整块省略——文法上允许空块，但规范不写空块。

`field_decl` 自身的形式见 §4.2。`legacy_bare_field_decl` 是把场声明直接写在 `model` 体下的旧写法，解析器仍接受（等价于把它放进一个隐式 `field` 块），但已废弃，新代码不得使用。

### 4.2 计算场声明 {#spec-4-2-计算场声明}

本节只给**单条**计算场声明的形式。它出现的位置是 §4.1 的 `field` 块；直接写在 `model` 体下是废弃兼容位置 `legacy_bare_field_decl`。

```ebnf
field_decl = field_head nl { field_item nl } "end" ;
field_head = canonical_field_head | legacy_field_head ;
canonical_field_head = field_name algorithm_call ;
legacy_field_head = field_name algorithm_call "<-" field_list ;

field_name = "#" ident ;
field_list = field_name { field_name } ;
algorithm_call = qualified_name [ "(" [ named_arg_list ] ")" ] ;

field_item = formula_call | inline_formula_decl | attr_assign ;
formula_call = qualified_name [ "(" [ formula_call_arg_list ] ")" ] | ref_call | legacy_hyphen_ref ;
formula_call_arg_list = formula_call_arg { "," formula_call_arg } ;
formula_call_arg = field_name | named_field_arg ;
named_field_arg = field_name "=" field_name ;
inline_formula_decl = "formula" [ ":" formula_kind ] [ "(" [ inline_formula_input_list ] ")" ] nl { formula_item nl } "end" ;
inline_formula_input_list = inline_formula_input { "," inline_formula_input } ;
inline_formula_input = field_name "(" ident_list ")" ;

ref_call = "ref" "(" string_lit ")" ;
legacy_hyphen_ref = ident "-" ident { "-" ident } ;
```

`legacy_field_head`（`#b str <- #a`）与 `legacy_hyphen_ref`（如裸写的 `d3hc-afi`）是仍接受但不推荐的兼容形式。

`field_name` 的 `ident` 部分不得是保留字（§14.4），故 `#field` **不是**合法场名。规范正文中出现的 `#field(...)` 是**元记号**（表示"任一场端口名"，作用类似 `#foo`），不是可书写的代码。

## 第 5 章 formula {#spec-第-5-章-formula}

### 5.1 声明与项 {#spec-5-1-声明与项}

```ebnf
formula_decl = "formula" qualified_name [ "(" [ formula_port_list ] ")" ] [ ":" formula_kind ] nl { formula_item nl } "end" ;

formula_kind       = "domain" | "boundary" | "interface" | "source" ;
formula_port_list  = formula_port { "," formula_port } ;
formula_port       = field_ref "(" ident_list ")" ;
field_ref          = "#" ident ;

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
  | external_call_stmt
  | mhs_io_stmt ;
```

如果省略类型，默认就是 `domain`。

### 5.2 formula_item 详细产生式 {#spec-5-2-formula_item-详细产生式}

```ebnf
coor_decl       = ( "coordinate" | "coor" ) "(" ident_list
                  [ "," "source" "=" ident ] ")" ;
unknown_stmt    = ( "unknown" | "unkn" ) "(" ident_list ")" ;
material_stmt   = ( "material" | "mate" ) "(" [ named_value_list ] ")" ;
parameter_stmt  = ( "parameter" | "para" ) "(" [ named_value_list ] ")" ;
named_value_list = named_value { "," named_value } ;
named_value     = ident [ "=" expr ] ;
runtime_stmt    = ( "runtime" | "runt" ) "(" ident_list ")" ;

sample_stmt     = "sample" "(" sample_binding { "," sample_binding }
                  [ "," "layer" "=" sample_layer ] ")" ;
sample_binding  = ident "<-" expr ;
sample_layer    = "iterate" | "previous" | "committed" ;

quadrature_stmt = ( "quadrature" | "quad" ) "(" ident ")" ;

array_stmt      = "array" "(" array_decl { "," array_decl } ")" ;
array_decl      = ident "(" integer { "," integer } ")" ;

mhs_io_stmt     = ( "read" | "write" ) "(" "mhs" "," ident ")" ;

weak_stmt       = weak_slot [ "(" ident_list ")" ] "=" expr ;
weak_slot       = "mass" | "damp" | "stif" | "stiffness" | "load" | "residual" | "jacobian" ;

elem_over        = "elem" "(" elem_atom { "," elem_atom } ")" ;
elem_atom       = ident | ident "->" ident ;
integ_over      = "integ" "(" ident ")" ;

proj_stmt       = "proj" "(" ident "<-" ident ")" ;
```

`sample_layer` 是**封闭三值表**，不接受用户自定义层名——尾部一旦允许 `| ident`，封闭表形同虚设。三值是否**都可用**由后端专用规范决定——核心语言不要求所有执行环境都提供三层存储，所选后端专用规范必须声明它支持的层集合以及省略 `layer` 时的默认值，见 [语言规范 §13.3](language-spec/domain.md)。

## 第 6 章 algorithm {#spec-第-6-章-algorithm}

```ebnf
algorithm_decl = "algorithm" ident [ "(" [ algorithm_param_list ] ")" ] nl { algorithm_item nl } "end" ;

algorithm_item =
    decl_stmt
  | attr_assign
  | initial_stmt
  | precompute_block
  | equation_block
  | solution_block
  | domain_attr
  | control_stmt
  | external_call_stmt ;

domain_attr        = "domain" "=" ( "volume" | "boundary" | ident ) ;
initial_stmt       = "initial" "(" ident_list ")" ;
precompute_block   = "precompute" nl { statement nl } "end" ;
equation_block     = "equation" nl { statement nl } "end" ;
solution_block     = "solution" ident nl { statement nl } "end" ;

algorithm_param_list = algorithm_param { "," algorithm_param } ;
algorithm_param      = field_name | legacy_field_param | ident [ "=" expr ] ;
legacy_field_param   = ident "::" "field" ;
```

`legacy_field_param`（如 `state::field`）是 `algorithm exp(#state)` 的弃用兼容写法。`field` 现为保留关键字（§14.4），`::field` 是它在文法中**唯一的非块位置**（另一处是 §4.1 的 `field_block`）——该形态仍属弃用兼容，新代码写 `algorithm exp(#state)`。

## 第 7 章 workflow {#spec-第-7-章-workflow}

```ebnf
workflow_decl = "workflow" ident [ "(" [ workflow_param_list ] ")" ] nl { workflow_item nl } "end" ;
model_workflow_block = "workflow" nl { workflow_item nl } "end" ;

workflow_item =
    workflow_call
  | start_stmt
  | solve_stmt
  | io_stmt
  | log_stmt
  | assignment
  | control_stmt ;

workflow_call = qualified_name [ "(" [ arg_list ] ")" ] ;
start_stmt    = "start"  "(" field_name [ "," named_arg_list ] ")" ;
solve_stmt    = "solve"  "(" field_name [ "," named_arg_list ] ")" ;

workflow_param_list = workflow_param { "," workflow_param } ;
workflow_param = field_name | ident [ "=" expr ] ;
```

`start_stmt` / `solve_stmt` 的**位置实参恰好一个**（目标场），其余位置实参不合法。具名实参的**键集合不在文法里约束**——`named_arg_list` 只约束形状（`name = expr`）；`start` / `solve` 各自接受哪些键、键值必须是场引用、裸标识符还是整数字面量，由语言规范 [§11.5.2](language-spec/resources.md#spec-11-5-2-start-建立计算场的运行状态) / [§11.5.3](language-spec/resources.md#spec-11-5-3-solve-执行一次求解或更新) 规定。解析期不校验键集合。

## 第 8 章 function {#spec-第-8-章-function}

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

return_stmt = "return" [ expr_list ] ;
call_stmt   = qualified_name "(" [ arg_list ] ")" ;

function_param_list = function_param { "," function_param } ;
function_param      = ident type_annot [ "=" expr ] ;
```

`function_param` 必须显式 `::type`。返回类型可显式 `::type`，也可由第一次 `return expr` 推断。

## 第 9 章 语句与控制流 {#spec-第-9-章-语句与控制流}

### 9.1 共享 statement 基础 {#spec-9-1-共享-statement-基础}

```ebnf
statement =
    decl_stmt
  | assignment
  | io_stmt
  | preset_stmt
  | log_stmt
  | call_stmt
  | external_call_stmt
  | control_stmt ;
```

`resource_specific_stmt`（`weak_stmt`、`proj_stmt`、`precompute_block`、`equation_block`、`solution_block`、`initial_stmt`、`domain_attr`、`workflow_call`、`start_stmt`、`solve_stmt`、`return_stmt`、`mhs_io_stmt`）由各资源在 `statement` 之外单独列出。

### 9.2 控制流 {#spec-9-2-控制流}

```ebnf
control_stmt = if_stmt | for_stmt | while_stmt | repeat_stmt | match_stmt | with_stmt ;
if_stmt      = "if" expr nl { statement nl } [ "else" nl { statement nl } ] "end" ;
for_stmt     = "for" ident "in" range_expr nl { statement nl } "end" ;
range_expr   = expr ":" expr ;
while_stmt   = "while" expr nl { statement nl } "end" ;
repeat_stmt  = "repeat" nl { statement nl } "until" expr ;
match_stmt   = "match" expr nl { case_clause } [ default_clause ] "end" ;
case_clause  = "case" expr nl { statement nl } ;
default_clause = "default" nl { statement nl } ;
with_stmt    = "with" named_assign_list nl { statement nl } "end" ;
```

### 9.3 I/O 与外部调用 {#spec-9-3-i-o-与外部调用}

```ebnf
io_stmt     = ( "read" | "write" ) "("
              ( io_target [ "," io_arg_list ]
              | bc_target "," ident_list ) ")" ;
preset_stmt = "preset" "(" io_target "," preset_assign_list ")" ;
preset_assign_list = ident "=" expr { "," ident "=" expr } ;
io_target   = "sys" | "mesh" | "mat" | "result" | "log" | state_target | ident ;
bc_target   = "bc" "(" field_name ")" ;
state_target = "unod" [ "(" state_owner ")" ] ;
state_owner  = "self" | field_name ;
log_stmt     = "log" "(" log_level "," arg_list ")" ;
log_level    = "info" | "warn" | "warning" | "error" ;

external_call      = "$" qualified_name "(" [ arg_list ] ")" ;
external_call_stmt = external_call ;
external_call_expr = external_call ;
```

`bc` 的逐步本质边界读写必须走 `bc_target`，不能省略场选择器，也不能把分量列表推广为任意表达式；其位置、分量绑定和读写语义见 [语言规范 §15.4](language-spec/domain.md)。

### 9.4 声明与赋值 {#spec-9-4-声明与赋值}

```ebnf
decl_stmt = ident { type_annot } [ "=" expr ] ;
assignment = lhs assign_op expr ;
lhs = index_lhs | typed_lhs | tuple_lhs | ident ;
typed_lhs  = ident type_annot { type_annot } ;
tuple_lhs  = ident "," ident { "," ident } ;
index_lhs  = qualified_name index_suffix ;
assign_op  = "=" | "+=" | "-=" | "*=" | "/=" ;
```

## 第 10 章 表达式 {#spec-第-10-章-表达式}

```ebnf
expr =
    literal
  | ident
  | field_name
  | tensor_expr
  | complex_expr
  | weak_test_expr
  | weak_pair_expr
  | call_expr
  | index_expr
  | external_call_expr
  | unary_expr
  | binary_expr
  | "(" expr ")" ;

tensor_expr      = "ten" "(" [ tensor_items ] ")" ;
tensor_items     = tensor_item { "," tensor_item } ;
tensor_item      = expr | "(" tensor_items ")" ;
complex_expr     = "|" expr ";" expr "|" ;
weak_test_expr   = "[" expr "]" ;
weak_pair_expr   = "[" expr ";" expr "]" ;

call_expr        = qualified_name "(" [ arg_list ] ")" ;
index_expr       = expr index_suffix ;
index_suffix     = "[" [ arg_list ] "]" ;
index_list       = expr { "," expr } ;

unary_expr = unary_op expr ;
binary_expr = expr binary_op expr ;
unary_op  = "+" | "-" | "!" ;
binary_op = "+" | "-" | "*" | "/" | "^" | "==" | "!=" | "<" | "< " | ">" | ">=" | "&&" | "||" ;
```

**调用与索引的区分**：调用与索引在字面上分离——`call_expr` 使用圆括号，`index_expr` 使用方括号 `index_suffix`。圆括号索引（`call_or_index_expr`）已退役，旧写法触发 `E-INDEX-PAREN-RETIRED`。

**微分糖衣**：`u/x` 在满足 [语言规范 §8.5](language-spec/expressions.md) 的条件时可解释为 `d(u, x)`；`u/x/y` 是非法的链式糖衣，发 `E-CHAIN-DERIV`。

### 10.1 内建标准函数 {#spec-10-1-内建标准函数}

```ebnf
builtin_call = ( "sqrt" | "abs" | "exp" | "log" | "sin" | "cos" | "tan"
               | "asin" | "acos" | "atan"
               | "atan2" | "mod" | "sign"
               | "max" | "min" )
               "(" [ arg_list ] ")" ;
```

`builtin_call` 是 `call_expr` 的特殊形式；签名检查按 [语言规范 §8.7](language-spec/expressions.md) 执行。

> **关于 `frac`：** 它**不在** `builtin_call` 产生式中。`frac(a, b)` 是除法运算符的显式无歧义前缀写法（[语言规范 §8.5.2](language-spec/expressions.md)），由 parser 在 `call_expr` / `builtin_call` 之前特判，**不**进函数解析。详见语言规范 §8.5 的"调用形语法的三个范畴"分层。EBNF 中它由 `frac_call` 单列产生式表达：
>
> ```ebnf
> frac_call = "frac" "(" expr "," expr ")" ;
> ```
>
> 此产生式与 `call_expr` / `builtin_call` 互斥，由 parser 顺序判定。

## 第 11 章 类型与字面量 {#spec-第-11-章-类型与字面量}

```ebnf
type_annot = "::" type_spec ;
type_spec  = "int" | "real" | "bool" | "string" | "cplx" | "ten" "(" type_rank ")" ;
type_rank  = integer | ident ;
```

```ebnf
literal    = real | integer | string_lit | bool_lit ;
bool_lit   = "true" | "false" ;
```

字面量、词法规则与类型推断边界见 [语言规范 §3.4](language-spec/lexical.md)、§5。

## 第 12 章 通用记号 {#spec-第-12-章-通用记号}

```ebnf
named_arg_list     = named_arg { "," named_arg } ;
named_arg          = ( field_ref | ident ) "=" expr ;
named_assign_list = ident "=" expr { "," ident "=" expr } ;
arg_list           = arg { "," arg } ;
arg                = expr | named_arg ;
io_arg_list        = expr { "," expr } ;
expr_list          = expr { "," expr } ;
ident_list         = ident { "," ident } ;
```

`named_arg` 用于**公式调用**的具名键必须带 `#`，即 `field_ref "=" arg`，否则触发 `E-FORMULA-PORT`。`material` / `parameter` 等声明内的 `named_value = ident [ "=" expr ]` 不受影响。

## 第 13 章 I/O 逻辑域 {#spec-第-13-章-i-o-逻辑域}

```ebnf
io_target_ext = "mhs" ;
```

`io_target` 在 §9.3 中定义；`mhs` 是 I/O 逻辑域之一，由 `mhs_io_stmt`（§5.2）单独产生式引用。

## 第 14 章 词法 {#spec-第-14-章-词法}

### 14.1 标识符与限定名 {#spec-14-1-标识符与限定名}

```ebnf
ident          = /[A-Za-z_][A-Za-z0-9_]*/ ;
qualified_name = ident { "." ident } ;
field_ref      = "#" ident ;
field_name     = "#" ident ;   (* 与 field_ref 等价的别名 *)
```

`qualified_name` 中的点号是逻辑名的一部分，不表示成员访问。

`ident` 不含保留关键字（§14.4），因此 `#field`、`#model` 之类不是合法场名；规范正文中的 `#field(...)` 只是元记号（§4.2）。

### 14.2 字面量正则 {#spec-14-2-字面量正则}

```ebnf
string_lit = /"([^"\\]|\\.)*"/ ;
integer    = /[0-9]+/ ;
real       = /[0-9]+ "." [0-9]* ([eE] [+-]? [0-9]+)?/ ;
```

复数与张量由构造器（`|re; im|`、`ten(...)`）生成，不是字面量。

### 14.3 注释 {#spec-14-3-注释}

```nml
// 行注释
/* 块注释 */
```

遗留的 `\`、`$cc`、`$c6` 之类写法不是 NML 注释。

### 14.4 关键字 {#spec-14-4-关键字}

下列字符串在 NML 中是保留关键字，不能用作 `ident`：

```text
model formula algorithm workflow function element quadrature
field
coordinate coor unknown unkn material mate parameter para
runtime runt sample
stiffness stif damping damp mass load residual jacobian
initial precompute equation solution
start solve read write log
default
if else for in while repeat until match case with end
return
int real bool string cplx ten true false
unod self mhs sys mesh mat bc result info warn warning error
ref
```

`field` 在文法中只出现在两处：`model` 体内的 `field_block` 块头（§4.1）与弃用的 `legacy_field_param`（§6）。

### 14.5 换行 {#spec-14-5-换行}

```ebnf
nl = /(\r?\n)+/ ;
```

`nl` 是语句分隔符，匹配一个或多个换行。块结构（`... end`）的 `end` 单独占一行。

## 第 15 章 保留扩展槽位 {#spec-第-15-章-保留扩展槽位}

下列槽位是为尚未定义的专用规范预留的语法位置，**当前未启用**：

| 槽位 | 拟支持的资源 |
|---|---|
| `top_level` 的新增分支 | 例如 `fvm-transport` 专用规范下的 `flux` 资源 |

专用规范在引入新的 `top_level` 分支时，必须：

1. 写出完整的 EBNF 产生式，作为本文件 `top_level` 多选的一支。
2. 在该专用规范的文档中给出语义约束、诊断码与示例。
3. 在该专用规范的文档中登记新扩展，并明确对核心语言的最小侵入面。

---

## 附录 A 本文件与既有规范文档的对应关系 {#spec-附录-a-本文件与既有规范文档的对应关系}

| 本文件章节 | 来源 |
|---|---|
| §3-§14（程序、顶层资源、model/formula/algorithm/workflow/function、语句、表达式、类型、记号、I/O、词法）| [语言规范 §3-§15](language-spec/lexical.md) |
| 附录 B 完整文法 | 无外部来源：本文件 §2-§14 产生式的机械汇总 |

## 附录 B 完整文法 {#spec-附录-b-完整文法}

本附录把 §2-§14 出现的全部产生式**机械汇总**到一处，便于一次性检索、复制进 parser 生成器或做交叉校验。
它不引入任何新产生式：**权威仍在各章正文**，本附录与正文不一致时以正文为准（正文含每个产生式的语义说明与约束）。
同一产生式在正文多章出现时（`field_ref` / `field_name`），此处只列首次定义。

```ebnf
(* ===== 第 2 章 程序结构 ===== *)
program = { top_level } ;

(* ===== 第 3 章 顶层资源 ===== *)
top_level =
    model_decl
  | formula_decl
  | algorithm_decl
  | workflow_decl
  | function_decl ;

(* ===== 第 4 章 model 与计算场 ===== *)
model_decl = "model" ident nl { model_item nl } "end" ;
model_item = attr_assign | field_block | model_workflow_block | legacy_bare_field_decl ;
attr_assign = ident "=" expr ;
field_block = "field" nl { field_decl nl } "end" ;
legacy_bare_field_decl = field_decl ;
field_decl = field_head nl { field_item nl } "end" ;
field_head = canonical_field_head | legacy_field_head ;
canonical_field_head = field_name algorithm_call ;
legacy_field_head = field_name algorithm_call "<-" field_list ;
field_name = "#" ident ;
field_list = field_name { field_name } ;
algorithm_call = qualified_name [ "(" [ named_arg_list ] ")" ] ;
field_item = formula_call | inline_formula_decl | attr_assign ;
formula_call = qualified_name [ "(" [ formula_call_arg_list ] ")" ] | ref_call | legacy_hyphen_ref ;
formula_call_arg_list = formula_call_arg { "," formula_call_arg } ;
formula_call_arg = field_name | named_field_arg ;
named_field_arg = field_name "=" field_name ;
inline_formula_decl = "formula" [ ":" formula_kind ] [ "(" [ inline_formula_input_list ] ")" ] nl { formula_item nl } "end" ;
inline_formula_input_list = inline_formula_input { "," inline_formula_input } ;
inline_formula_input = field_name "(" ident_list ")" ;
ref_call = "ref" "(" string_lit ")" ;
legacy_hyphen_ref = ident "-" ident { "-" ident } ;

(* ===== 第 5 章 formula ===== *)
formula_decl = "formula" qualified_name [ "(" [ formula_port_list ] ")" ] [ ":" formula_kind ] nl { formula_item nl } "end" ;
formula_kind       = "domain" | "boundary" | "interface" | "source" ;
formula_port_list  = formula_port { "," formula_port } ;
formula_port       = field_ref "(" ident_list ")" ;
field_ref          = "#" ident ;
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
  | external_call_stmt
  | mhs_io_stmt ;
coor_decl       = ( "coordinate" | "coor" ) "(" ident_list
                  [ "," "source" "=" ident ] ")" ;
unknown_stmt    = ( "unknown" | "unkn" ) "(" ident_list ")" ;
material_stmt   = ( "material" | "mate" ) "(" [ named_value_list ] ")" ;
parameter_stmt  = ( "parameter" | "para" ) "(" [ named_value_list ] ")" ;
named_value_list = named_value { "," named_value } ;
named_value     = ident [ "=" expr ] ;
runtime_stmt    = ( "runtime" | "runt" ) "(" ident_list ")" ;
sample_stmt     = "sample" "(" sample_binding { "," sample_binding }
                  [ "," "layer" "=" sample_layer ] ")" ;
sample_binding  = ident "<-" expr ;
sample_layer    = "iterate" | "previous" | "committed" ;
quadrature_stmt = ( "quadrature" | "quad" ) "(" ident ")" ;
array_stmt      = "array" "(" array_decl { "," array_decl } ")" ;
array_decl      = ident "(" integer { "," integer } ")" ;
mhs_io_stmt     = ( "read" | "write" ) "(" "mhs" "," ident ")" ;
weak_stmt       = weak_slot [ "(" ident_list ")" ] "=" expr ;
weak_slot       = "mass" | "damp" | "stif" | "stiffness" | "load" | "residual" | "jacobian" ;
elem_over        = "elem" "(" elem_atom { "," elem_atom } ")" ;
elem_atom       = ident | ident "->" ident ;
integ_over      = "integ" "(" ident ")" ;
proj_stmt       = "proj" "(" ident "<-" ident ")" ;

(* ===== 第 6 章 algorithm ===== *)
algorithm_decl = "algorithm" ident [ "(" [ algorithm_param_list ] ")" ] nl { algorithm_item nl } "end" ;
algorithm_item =
    decl_stmt
  | attr_assign
  | initial_stmt
  | precompute_block
  | equation_block
  | solution_block
  | domain_attr
  | control_stmt
  | external_call_stmt ;
domain_attr        = "domain" "=" ( "volume" | "boundary" | ident ) ;
initial_stmt       = "initial" "(" ident_list ")" ;
precompute_block   = "precompute" nl { statement nl } "end" ;
equation_block     = "equation" nl { statement nl } "end" ;
solution_block     = "solution" ident nl { statement nl } "end" ;
algorithm_param_list = algorithm_param { "," algorithm_param } ;
algorithm_param      = field_name | legacy_field_param | ident [ "=" expr ] ;
legacy_field_param   = ident "::" "field" ;

(* ===== 第 7 章 workflow ===== *)
workflow_decl = "workflow" ident [ "(" [ workflow_param_list ] ")" ] nl { workflow_item nl } "end" ;
model_workflow_block = "workflow" nl { workflow_item nl } "end" ;
workflow_item =
    workflow_call
  | start_stmt
  | solve_stmt
  | io_stmt
  | log_stmt
  | assignment
  | control_stmt ;
workflow_call = qualified_name [ "(" [ arg_list ] ")" ] ;
start_stmt    = "start"  "(" field_name [ "," named_arg_list ] ")" ;
solve_stmt    = "solve"  "(" field_name [ "," named_arg_list ] ")" ;
workflow_param_list = workflow_param { "," workflow_param } ;
workflow_param = field_name | ident [ "=" expr ] ;

(* ===== 第 8 章 function ===== *)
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
return_stmt = "return" [ expr_list ] ;
call_stmt   = qualified_name "(" [ arg_list ] ")" ;
function_param_list = function_param { "," function_param } ;
function_param      = ident type_annot [ "=" expr ] ;

(* ===== 第 9 章 语句与控制流 ===== *)
statement =
    decl_stmt
  | assignment
  | io_stmt
  | log_stmt
  | call_stmt
  | external_call_stmt
  | control_stmt ;
control_stmt = if_stmt | for_stmt | while_stmt | repeat_stmt | match_stmt | with_stmt ;
if_stmt      = "if" expr nl { statement nl } [ "else" nl { statement nl } ] "end" ;
for_stmt     = "for" ident "in" range_expr nl { statement nl } "end" ;
range_expr   = expr ":" expr ;
while_stmt   = "while" expr nl { statement nl } "end" ;
repeat_stmt  = "repeat" nl { statement nl } "until" expr ;
match_stmt   = "match" expr nl { case_clause } [ default_clause ] "end" ;
case_clause  = "case" expr nl { statement nl } ;
default_clause = "default" nl { statement nl } ;
with_stmt    = "with" named_assign_list nl { statement nl } "end" ;
io_stmt     = ( "read" | "write" ) "("
              ( io_target [ "," io_arg_list ]
              | bc_target "," ident_list ) ")" ;
io_target   = "sys" | "mesh" | "mat" | "result" | "log" | state_target | ident ;
bc_target   = "bc" "(" field_name ")" ;
state_target = "unod" [ "(" state_owner ")" ] ;
state_owner  = "self" | field_name ;
log_stmt     = "log" "(" log_level "," arg_list ")" ;
log_level    = "info" | "warn" | "warning" | "error" ;
external_call      = "$" qualified_name "(" [ arg_list ] ")" ;
external_call_stmt = external_call ;
external_call_expr = external_call ;
decl_stmt = ident { type_annot } [ "=" expr ] ;
assignment = lhs assign_op expr ;
lhs = index_lhs | typed_lhs | tuple_lhs | ident ;
typed_lhs  = ident type_annot { type_annot } ;
tuple_lhs  = ident "," ident { "," ident } ;
index_lhs  = qualified_name index_suffix ;
assign_op  = "=" | "+=" | "-=" | "*=" | "/=" ;

(* ===== 第 10 章 表达式 ===== *)
expr =
    literal
  | ident
  | field_name
  | tensor_expr
  | complex_expr
  | weak_test_expr
  | weak_pair_expr
  | call_expr
  | index_expr
  | external_call_expr
  | unary_expr
  | binary_expr
  | "(" expr ")" ;
tensor_expr      = "ten" "(" [ tensor_items ] ")" ;
tensor_items     = tensor_item { "," tensor_item } ;
tensor_item      = expr | "(" tensor_items ")" ;
complex_expr     = "|" expr ";" expr "|" ;
weak_test_expr   = "[" expr "]" ;
weak_pair_expr   = "[" expr ";" expr "]" ;
call_expr        = qualified_name "(" [ arg_list ] ")" ;
index_expr       = expr index_suffix ;
index_suffix     = "[" [ arg_list ] "]" ;
index_list       = expr { "," expr } ;
unary_expr = unary_op expr ;
binary_expr = expr binary_op expr ;
unary_op  = "+" | "-" | "!" ;
binary_op = "+" | "-" | "*" | "/" | "^" | "==" | "!=" | "<" | "< " | ">" | ">=" | "&&" | "||" ;
builtin_call = ( "sqrt" | "abs" | "exp" | "log" | "sin" | "cos" | "tan"
               | "asin" | "acos" | "atan"
               | "atan2" | "mod" | "sign"
               | "max" | "min" )
               "(" [ arg_list ] ")" ;
frac_call = "frac" "(" expr "," expr ")" ;

(* ===== 第 11 章 类型与字面量 ===== *)
type_annot = "::" type_spec ;
type_spec  = "int" | "real" | "bool" | "string" | "cplx" | "ten" "(" type_rank ")" ;
type_rank  = integer | ident ;
literal    = real | integer | string_lit | bool_lit ;
bool_lit   = "true" | "false" ;

(* ===== 第 12 章 通用记号 ===== *)
named_arg_list     = named_arg { "," named_arg } ;
named_arg          = ( field_ref | ident ) "=" expr ;
named_assign_list = ident "=" expr { "," ident "=" expr } ;
arg_list           = arg { "," arg } ;
arg                = expr | named_arg ;
io_arg_list        = expr { "," expr } ;
expr_list          = expr { "," expr } ;
ident_list         = ident { "," ident } ;

(* ===== 第 13 章 I/O 逻辑域 ===== *)
io_target_ext = "mhs" ;

(* ===== 第 14 章 词法 ===== *)
ident          = /[A-Za-z_][A-Za-z0-9_]*/ ;
qualified_name = ident { "." ident } ;
string_lit = /"([^"\\]|\\.)*"/ ;
integer    = /[0-9]+/ ;
real       = /[0-9]+ "." [0-9]* ([eE] [+-]? [0-9]+)?/ ;
nl = /(\r?\n)+/ ;

```
