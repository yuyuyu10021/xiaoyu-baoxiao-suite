# NOTICE

baoxiao-suite 是组合技能，内置代码来自以下开源项目的本地拷贝（未改动）：

| 组件 | 来源 | 许可证 |
|---|---|---|
| `fapiao_kit/` | [labulaka-ai/fapiao-kit](https://github.com/labulaka-ai/fapiao-kit) | Apache-2.0 |
| `packet/`、`references/compliance.md` | [xntj-ai/baoxiao](https://github.com/xntj-ai/baoxiao) | MIT |

新增部分（本仓库自有，MIT）：
- `SKILL.md`、`scripts/suite.py`、`references/packet-fields.md`、`rules.example.toml`

内置库的运行时依赖：pypdf（fapiao_kit）、pymupdf + Chrome/Edge（packet 渲染）。
