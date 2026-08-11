# AI大富翁项目适配

## 目录

1. 根目录标记
2. 必读文件
3. 分支矩阵
4. 标准工具链
5. 当前关键阻断

## 1. 根目录标记

项目根目录通常同时包含：

- `engine/`
- `world/`
- `personas/`
- `persona_cards/`
- `schemas/`
- `tools/`
- `story/`

不要依赖绝对路径。先从当前工作目录向上定位标记文件。

## 2. 必读文件

按顺序读取：

1. `AGENTS.md`
2. `HANDOFF.md`
3. `engine/rules.md`
4. `docs/V23_SINGLE_PATH_CANDIDATE.md`
5. `docs/V2_DESIGN.md`
6. `docs/ENGINEERING_GUARDRAILS.md`
7. `docs/TRANSLATOR_GUIDE.md`

只读取任务需要的详细数据。Actor 不得读取这组 ENGINE-ONLY 文档，而应只读取生成后的个人信息包。

## 3. 分支矩阵

### v1.1 历史正典

- 引擎：`engine/simulate.py`
- 用途：复现旧版2000—2009及竞争对照。
- 不要在这里加入 v2/v2.3 机制。

### v2.1 盲审主线

- 引擎：`engine/simulate_v2.py`
- 支持 `--checkpoint-in` 与 `--checkpoint-out`，可逐年续跑。
- 包含竞争三因子、自动DQ、季度入场、财富三要素、破产恢复和压力卡。
- 决策目录通常为 `engine/decisions_v2/`。

### v2.2 combo 候选

- 引擎：`engine/simulate_v22_combo.py`
- 以单年候选运行器为主，不要自动当作正典。

### v2.3 single-path 候选

- 引擎：`engine/simulate_v23_single_path.py`
- 禁止 `side_business`，允许只扣现金的 `career_invest`。
- 要求 story source、Actor manifest 与 translator revision，强调证据链。
- 当前运行器创建全新 `Sim` 并只跑指定单年，没有 checkpoint 输入参数；因此不能直接从2000状态续推2001。
- 在未实现续跑前，不要声称 v2.3 已具备2001—2026完整推演能力，也不要静默切回 v2.1。

## 4. 标准工具链

### 信息包

```bash
python3 tools/context_pack.py --year 2000 --all
python3 tools/context_pack.py --year 2001 --all --report <历年report文件名>
```

生成后检查 `engine/output/context/<year>_hashes.json`，并确保每个 Actor 只读取自己的 `<year>_<actor>.txt`。

### 决策校验

通用校验器默认读取 `engine/decisions/`，候选目录可能需要单独调用脚本函数或先确认工具是否支持 `--decisions`；不要因命令帮助文本与实现不一致而误报通过。

单路径校验：

```bash
python3 tools/validate_single_path.py <decision.json>
```

资金校验：

```bash
python3 tools/translate_check.py --year <year> --decisions <decision-dir> --opening
python3 tools/translate_check.py --year <year> --decisions <decision-dir> --checkpoint <checkpoint.json>
```

未来知识扫描：

```bash
python3 tools/audit_scan.py <year>
```

扫描器默认检查历史 `story/` 与 `engine/decisions/`；候选线位于其他目录时，必须确认覆盖范围。零 ERROR 仅代表词法层通过。

### v2.1 续跑示例

```bash
python3 engine/simulate_v2.py \
  --start 2001 --end 2001 --seed 42 --rng keyed \
  --decisions engine/decisions_v2 \
  --checkpoint-in engine/output/checkpoint_2000_seed42_v2blind.json \
  --checkpoint-out engine/output/checkpoint_2001_seed42_v2blind.json
```

这只是命令模板；运行前必须确认用户选择的是 v2.1 分支。

### v2.3 单年候选示例

```bash
python3 engine/simulate_v23_single_path.py \
  --year 2000 --seed 42 \
  --decisions <decision-dir> \
  --outdir engine/output \
  --tag <tag> \
  --story-source <story-path> \
  --actor-manifest <manifest-path> \
  --translator-revision 1
```

## 5. 当前关键阻断

- v2.3 运行器缺少 checkpoint 续跑能力。
- 后续年代竞争数据可能不完整；进入新阶段前检查 `world/rivals_v2.json`。
- 上市、历史惯性护盾和生态位置换在不同分支的实现程度不同。
- 部分校验器固定扫描旧目录，候选分支必须验证覆盖面。
- 视频产物可能仍引用旧正典；商业推演定稿前不要自动重建视频。
