# Kimi Dev Cookbook（Kimi API 生产级实战手册）

**Kimi API 的生产级做法：隐私优先的提示、可审计的工具调用、经过校验的 JSON 输出、长文档问答。已用 kimi-k3 实测。**

[English](README.md) · MIT 开源 · Python 3.10+ · 离线单元测试

把产品迁到 Kimi 上的团队，总会卡在同几个问题上：*个人数据能不能发给模型？价格和限额怎么保证不被模型"编"出来？出了问题怎么证明模型做了什么？* 每个示例用一段可以直接复制进自己代码的小脚本，回答其中一个问题。示例用了支付和医疗数据，因为这些问题在这两个领域最难。

| # | 示例 | 用到的 Kimi 能力 | 生产场景 |
|---|---|---|---|
| 00 | 列出可用模型 | `/v1/models` | 锁定你验证过的模型版本 |
| 01 | 快速上手 | 兼容 OpenAI 的对话接口 | 国际站 / 国内站切换，密钥不写进代码 |
| 02 | 脱敏 → 提问 → 还原 | 对话 | 英国个人信息（NHS 号、NI 号、IBAN、银行卡、Sort code、手机、邮编、邮箱）不出本机 |
| 03 | 支付场景的工具调用 | `tools` / `tool_calls` | 汇率和筛查规则留在自己的代码里，每次调用都记审计日志 |
| 04 | 结构化抽取 | JSON 模式 | 本地校验字段，出错自动带着错误重试一次 |
| 05 | 长文档问答 | 长上下文 | 整份制度直接放进提示词，每句结论都标段落出处，不用向量数据库 |

## 快速开始

```bash
git clone https://github.com/d5out/kimi-dev-cookbook
cd kimi-dev-cookbook
pip install -e .

cp .env.example .env          # 填入密钥；.env 不会被提交
set -a; source .env; set +a

python examples/00_list_models.py
python examples/01_quickstart.py
```

国际站密钥在 platform.moonshot.ai 申请，国内站在 platform.moonshot.cn。**两个站的密钥不通用**，用国内站密钥要设 `KIMI_REGION=china`，这是报 401 最常见的原因。

## 关于 Kimi 的三个要点

1. **接口兼容 OpenAI**：官方 `openai` SDK 把 `base_url` 换成 `https://api.moonshot.ai/v1` 就能用。
2. **模型 ID 会更新**：不要写死，先跑示例 00，再用 `KIMI_MODEL` 锁定你测试过的版本。
3. **长上下文改变架构**：单份制度、合同或规则手册，整篇放进提示词（示例 05）比搭检索系统更简单，也更容易审计。

## 常见问题

2026 年 11 月 30 日，六个示例都已在国际站用 `kimi-k3` 实际跑通。

| 报错或现象 | 原因 | 解决办法 |
|---|---|---|
| `401 Invalid Authentication` | 密钥属于另一个站点 | 国内站密钥要设 `KIMI_REGION=china`，或者改用 platform.moonshot.ai 的密钥 |
| `400 invalid temperature: only 1 is allowed for this model` | `kimi-k3` 是推理模型，只接受默认的 temperature | 从 OpenAI 迁移过来的代码要删掉 `temperature` 参数。本仓库的示例都没有设置它 |
| 回答比预想的慢，token 也用得多 | 推理过程的 token 也算输出：示例 01 的 1,053 个输出 token 里，860 个是推理 | 估算成本和延迟时把它算进去；看 `usage.completion_tokens_details.reasoning_tokens` |

## 生产环境的设计取舍

- **模型做判断，代码做计算**：示例 03 里由 Kimi 决定调用哪个工具、解释结果，汇率、手续费和筛查阈值都是可测试、可给审计看的 Python 函数。
- **发送前先最小化**：示例 02 用占位符替换个人标识，并用校验位（NHS mod-11、IBAN mod-97、Luhn）减少误判。姓名和自由文本地址需要再加实体识别模型，本仓库只作教学示例。
- **信任但要校验**：JSON 模式只保证格式合法，不保证内容正确，示例 04 在本地校验。
- **全程留痕**：`run_tool_loop(..., audit_log=[])` 记录每次工具调用的名称、参数和结果。

## 免责声明

示例中的汇率、阈值、高风险国家列表和诊所制度都是**虚构的演示数据**，不构成法律或合规建议。
