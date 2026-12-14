# nml-spec

NML 规范的独立仓库，收录 v0.5 规范草案与 v0.6 概念工作稿。

- `versions/v0.5/`：尚未冻结的 v0.5 规范站点源码，构建到 `https://spec.nml-lang.org/v0.5/`。
- `docs/`：开发版站点源码，目标地址 `https://spec.nml-lang.org/dev/`，仅收录工作稿与概念变更；CI 只做 `mkdocs build --strict -f mkdocs.yml` 校验，暂不发布。
- `scripts/migrate_spec.py`：从旧版规范文档生成带 frontmatter 与标题锚点的站点页面，并产出 `redirects.csv`、`SHA256SUMS.txt`。

## 同步 site-kit

共享站点工具包 `nml-site-kit/` 是与本仓库同级的独立仓库，以复制方式引入（不使用 symlink/junction）。在仓库根目录执行：

```bash
python ../nml-site-kit/scripts/sync-site-kit.py
```

脚本把工具包复制到 `site-kit/`，并写入 `SOURCE_SHA` 记录来源提交号。`site-kit/` 已列入 `.gitignore`，不入库。

## 构建与校验

先在仓库根目录安装依赖（本仓库通过 `-r site-kit/requirements.lock` 继承工具包依赖）：

```bash
pip install -r requirements.txt
```

复制静态资源到两个站点的文档目录，再做严格构建：

```bash
cp -r site-kit/assets docs/assets
cp -r site-kit/assets versions/v0.5/assets
mkdocs build --strict -f mkdocs-v0.5.yml
mkdocs build --strict -f mkdocs.yml
```

站点门禁还包含 `node site-kit/scripts/check-site.mjs .`（链接、镜像与遗留路径检查）和 `python site-kit/scripts/build-site-meta.py . --base-url https://spec.nml-lang.org`（sitemap / 搜索索引）。`qa_math.py` 不参与规范站门禁。

## 迁移脚本测试

```bash
python -m unittest discover -s scripts -p "*_test.py" -v
```

从旧规范目录重新生成站点页面：

```bash
python scripts/migrate_spec.py <旧规范目录> <空的临时目录>
```

## 发布前检查

`site-kit.lock` 必须指向已验证的工具包提交。本地跨仓联调时允许 `python ../nml-site-kit/scripts/sync-site-kit.py --local`。在同步后进入 `site-kit` 执行 `npm ci` 和 `npx playwright install chromium`，再回到本站根目录运行以下命令。

```sh
node site-kit/tests/rendered.spec.mjs site-dev
python scripts/stage_release.py --preview
```

在临时新克隆中演练，命令会创建本地 nml-candidate 分支。仅已冻结的 v0.5 标签可进入正式部署。预览配置使用版本路径，mike 使用 mkdocs-release.yml 并追加版本。SHA256SUMS.txt 记录目标文件字节，源稿只读。旧仓 URL 需在 P6 添加迁移说明。
