# nml-spec

[简体中文](README.zh-CN.md) | English

NML (Numerical PDE Modeling Language) is a modeling language for the numerical solution of partial differential equations. It lets researchers describe physical problems in terms of material properties, equations, and solution steps, keeping the mathematical model separate from code generated for a specific backend so that readers can verify the mathematical meaning directly. This repository contains the NML language specification: the v0.5 draft specification and the v0.6 concept working draft.

## What problem does NML solve?

Solving a partial differential equation usually follows this path: write down a mathematical model from the geometry, materials, loads, and boundary conditions, then have a numerical solver translate it into a discrete space and an algebraic system. Along this path, the mathematical formulation, computational resources, numerical algorithms, and execution flow are often scattered across different programs and documents, making them hard to cross-check.

NML provides a unified modeling language for this path, allowing four kinds of content to be expressed in a single source program:

- `formula`: domain formulas describing weak-form contributions together with materials and parameters;
- `model`: model definitions organizing unknowns, coefficients, and their correspondence;
- `algorithm`: algorithms describing element kernels, integration, and solution procedures;
- `workflow`: workflows organizing the complete sequence of execution steps.

The language specification defines only NML semantics that are independent of the target language, backend, and discretization method; backend-specific code generation and toolchain behavior are handled by other projects.

## NML and NForge

NML is an open language specification. This repository contains specification documents only—no implementation or software product. NForge is a product conforming to the NML specification: a software generation platform for professional physics computing, released in three components.

- **NForge Core**: implements NML validation and builds, translating NML projects into solver code.
- **NForge Studio**: a desktop modeling environment for writing and managing NML models, invoking Core for code generation.
- **NForge Cloud**: account services and product distribution, providing registration and downloads for Studio.

Specification and implementation are separate: NML defines the language semantics, and NForge is a product built on those semantics. The specification in this repository is intended for all NML implementers and is not bound to any specific product; references to toolchains in the text only delineate responsibilities and do not constitute a normative definition of NForge features. To get started with modeling, download Studio from [NForge Cloud](https://nforge.cn/).

## Repository contents

- `versions/v0.5/`: source of the v0.5 specification site, published at `https://spec.nml-lang.org/v0.5/`. This is the collected specification document set: the main specification (language specification and EBNF), explanatory documents (standard library reference), data format (preprocessing data file format), and terminology specification.
- `docs/`: source of the development site for the v0.6 concept working draft, targeting `https://spec.nml-lang.org/dev/`; currently build-validated only, not published.
- `scripts/migrate_spec.py`: generates site pages with frontmatter and heading anchors from the legacy specification documents, and produces `redirects.csv` and `SHA256SUMS.txt`.

## Where to start reading

- To check how a rule is written: start with "Scope and Conformance" and "Lexical" in the [v0.5 language specification](https://spec.nml-lang.org/v0.5/language-spec/); the [EBNF specification](https://spec.nml-lang.org/v0.5/ebnf/) is the sole source of the grammar.
- To learn the language and solution methods systematically: read the [NML Theory and Practice tutorial](https://book.nml-lang.org/).
- For terminology: refer to the [NML Terminology and Usage Specification](https://spec.nml-lang.org/v0.5/terminology/).
- To set up the environment, build, or validate the site: see [DEVELOPMENT.md](DEVELOPMENT.md).

## License

Copyright (c) 2026 NewtonRank (理秩科技).

- Documentation, specification text, and examples in this repository are licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/); see [LICENSE](LICENSE). Sharing and adaptation, including commercial use, are permitted with attribution.
- Tooling and scripts under `scripts/` are licensed under [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0); see [LICENSE-CODE](LICENSE-CODE) and [scripts/NOTICE](scripts/NOTICE).
- Third-party assets retain their respective licenses.
