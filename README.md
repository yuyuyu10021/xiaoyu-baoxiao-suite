# xiaoyu-baoxiao-suite · 中国发票报销一条龙 Skill

把杂乱的发票文件夹变成可打印签字的正式报销材料：**离线脚本算死账保隐私 + 大模型视觉认歪拍图**，一次性输出 Excel 汇总、按月归档原件、查重台账 CSV 以及 6 页 A4 打印级报销单 PDF 包。

## 核心分工原理

1. **本地离线脚本（`fapiao_kit/`）管死算术和隐私**：
   - 自动解析国内标准 `.pdf` / `.ofd` / `.xml` 电子发票，合并一票多存；
   - 按 20 位发票号码自动查重，按单位规则检查抬头与 18 位税号；
   - 导出 3 表 `发票汇总.xlsx`（明细 / 类别小计 / 需处理清单），全在本地跑，不传发票数据上云。
2. **大模型视觉识图 + 打印排版（`packet/`）管歪拍图与交差成片**：
   - 遇到脚本拆不出文字的手机拍照发票（`.jpg`/`.png`），交给大模型视觉读出金额、税额、大写金额和发票号，并要求人眼复核；
   - 生成直接可打印签字的 6 页 `报销单.pdf`（封面汇总签字栏 + 费用占比与合规自检页 + 逐票嵌原图明细页）与 `发票查重台账.csv`。
3. **实战避坑补丁全固化在 `scripts/suite.py`**：
   - Windows 文件锁避让：旧 Excel 或 `报销单.pdf` 正打开预览时，自动改存 `*_v2.xlsx` 或 `v2/`，不覆写崩溃；
   - 部门留空采用全角空格占位，避免 HTML 渲染出现字面量 `&nbsp;`；
   - 单位抬头与税号外置到 `rules.toml`，换公司只需改配置文件。

## 快速开始

1. **环境依赖**
   - Python 3.11+（使用内置 `tomllib`）
   - 安装 Python 依赖：`pip install pypdf pymupdf`
   - 本地安装 Chrome 或 Edge 浏览器（无头模式渲染 A4 PDF）
2. **配置单位规则**
   - 复制 `rules.example.toml` 为 `rules.toml`，填入你单位的发票抬头与 18 位税号（`rules.toml` 已列入 `.gitignore`，不会误传仓库）。
3. **作为 AI Agent Skill 使用**
   - 将本目录放入你的 Agent Skill 目录（如 `~/.agents/skills/baoxiao-suite/`）。
   - **重要防撞车提醒**：如果你之前单独装过旧的 `fapiao-kit` 或 `baoxiao`，请先将旧的卸载/移除，否则新窗口触发词重叠容易导致 AI 调回旧版。

## 合规底线声明

- **不做联网真伪查验**：本工具仅用于本地整理、查重、抬头核对与报销单排版，无法判断电子发票是否已被作废或红冲；正式交财务前请务必登录国家税务总局全国增值税发票查验平台（`https://inv-veri.chinatax.gov.cn`）核验真伪，并按月留存电子发票原件。
- **用途说明须人工核正**：报销单上由 AI 推断的用途说明为草稿，事由必须真实并由报销人核对；拍照发票的金额与发票号请对照原图二次确认。

## 开源协议与致谢

本仓库整合自两个优秀开源项目（保留原许可与致谢详见 [NOTICE.md](./NOTICE.md)）：
- `fapiao_kit/`：源自 [labulaka-ai/fapiao-kit](https://github.com/labulaka-ai/fapiao-kit)（Apache-2.0）
- `packet/`、`references/compliance.md`：源自 [xntj-ai/baoxiao](https://github.com/xntj-ai/baoxiao)（MIT）
- 整合脚本 `scripts/suite.py`、技能定义与文档：MIT License（详见 [LICENSE](./LICENSE)）
