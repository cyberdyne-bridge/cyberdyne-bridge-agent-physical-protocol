# Critical Protocol: NEKXSR Core (CPNC)

**A fact-grounded control-plane protocol for agents acting in the physical world**

> 临界协议：中枢核（CPNC）是一个实验性的、事实优先的控制面协议族。
> **CBAP** 是 CPNC 下的 Agent ↔ 设备控制子协议（v1）。
> 本仓库是协议规范、参考实现、安全验证与评测材料的集合。
> Minecraft 仅作为低成本、可观测、可复现的物理世界沙盒。

[![CPNC](https://img.shields.io/badge/CPNC-Critical%20Protocol-0f766e?style=flat-square)](spec/README.md)
[![CBAP](https://img.shields.io/badge/CBAP-v1-14b8a6?style=flat-square)](spec/README.md)
[![Conformance](https://img.shields.io/badge/conformance-132%2F132-14b8a6?style=flat-square)](tools/cbap_conformance.py)
[![PQ TLS](https://img.shields.io/badge/PQ%20TLS-TLS%201.3%20%2B%20X25519MLKEM768-0f766e?style=flat-square)](docs/CPNC-TLS-PQC.md)
[![Verify](https://github.com/cyberdyne-bridge/cyberdyne-bridge-agent-physical-protocol/actions/workflows/verify.yml/badge.svg)](https://github.com/cyberdyne-bridge/cyberdyne-bridge-agent-physical-protocol/actions/workflows/verify.yml)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square)](kernel/)
[![License](https://img.shields.io/badge/license-MIT-111827?style=flat-square)](LICENSE)

[English](README.en.md) · [官网](https://www.cyberdyne-bridge.com/) · [规范](spec/README.md) · [安全边界](docs/SECURITY-HARDENING.md) · [文档索引](docs/README.md)

---

## 摘要

物理世界智能体的执行结果不能由 Agent 的自我报告决定。预测模型的损失、工具调用的返回值、Agent 返回的 `result.ok` 都只是代理指标：它们可能在设备状态没有改变时仍然“看起来成功”。本文档将这一失效模式称为**验收坍缩（acceptance collapse）**：当验收谓词只依赖 Agent 声明、或缺少独立事实来源时，“常量成功”会成为退化的最优策略。

CPNC（Critical Protocol: NEKXSR Core）研究这一问题，并给出一个**实验性、事实优先的控制面协议族**。Agent 只能提出动作；内核通过能力、租约、fencing token、审批和急停控制执行，并且只接受来自独立设备/服务端事实的验收结果。CBAP 是 CPNC 下负责 Agent ↔ 设备控制面的子协议，定义了会话、租约、幂等、取消、急停、事实回传和审计的线协议。

**术语约定：** 验收坍缩是问题，不是 CPNC 本身；CPNC 是针对该问题的一种实验性协议做法。完整约定见 [`NAMING.md`](NAMING.md)。

---

## 1. 研究问题

在信息不完整、动作有代价、环境会变化的物理世界中，Agent 需要什么接口、权限边界和验收判据？

本文关注四个问题：

1. **执行权威**：Agent 可以提出动作，但不能自行获得设备写权限；多 Agent 竞争时需要租约和 fencing。
2. **事实验收**：任务是否完成，必须由独立于 Agent 的设备/服务端事实决定，而不是 Agent 声明。
3. **失败可控**：未知输入、过期状态、异常和审计失败必须 fail-closed；急停不需要 Agent 批准。
4. **可观测与可复现**：关键动作必须可审计；评测必须能够在新的随机环境中重复。

CPNC 不研究感知、表示学习或通用规划；它规定的是智能体在物理世界执行动作时的权威边界和证据边界。相关概念背景可参见 [`docs/CPNC-PAPER-DRAFT-2026-11-19.md`](docs/CPNC-PAPER-DRAFT-2026-11-19.md)。

---

## 2. 设计主张

```text
Agent 可以替换；
设备驱动可以替换；
验收判据必须独立于 Agent。
```

更准确地说：

- Agent 是可错的提议者，不是事实来源；
- Kernel 持有设备权威，而不是 Agent；
- 验收必须读取独立于 Agent 声明的设备/服务端事实；
- 失败必须 fail-closed；急停无需 Agent 批准；
- 恢复/解除急停必须经过受限的人工/管理员路径；
- 关键动作必须写入可验证的审计链。

---

## 3. 架构

![CPNC 架构：Agent、CBAP-U、Kernel、CBAP-D、Driver 与独立事实](docs/figures/cpnc-architecture.png)

*图 1：控制面与证据面。Kernel 持有执行权威；验收读取独立设备/服务端事实。*

![一次事实优先动作的时序](docs/figures/cbap-sequence.png)

*图 2：动作授权、设备执行、事实回流与验收。*

更多说明见 [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)。给自动化 Agent 与研究者的阅读指南见 [`AGENTS.md`](AGENTS.md)、机读索引 [`llms.txt`](llms.txt)、引用信息 [`CITATION.cff`](CITATION.cff)。

```text
          ┌──────────────────────────────────────────────┐
          │                   Agent                      │
          │       planner / policy / learned model       │
          └──────────────────────┬───────────────────────┘
                                 │ CBAP-U
                                 │ intent / action / lease
          ┌──────────────────────▼───────────────────────┐
          │               CPNC Kernel                    │
          │ capability · lease · fencing · approval      │
          │ estop · audit · independent-fact validation  │
          └──────────────────────┬───────────────────────┘
                                 │ CBAP-D
                                 │ device action / state
          ┌──────────────────────▼───────────────────────┐
          │                Driver / Adapter              │
          │     Minecraft · MCP · desktop · simulator    │
          └──────────────────────┬───────────────────────┘
                                 │
                       ┌─────────▼─────────┐
                       │ Device / Server   │
                       │ independent facts │
                       └───────────────────┘
```

层次边界：

- **CBAP-U**：Agent 侧系统调用与请求格式；
- **CBAP Kernel**：会话、能力、租约、fencing、审批、急停、取消、审计与事实验收；
- **CBAP-D**：设备侧驱动 ABI；
- **Driver**：具体设备/环境适配，不替 Agent 决定任务是否完成；
- **Device / Server**：独立事实来源。

详见 [`spec/README.md`](spec/README.md) 与 [`docs/REPO_LAYOUT.md`](docs/REPO_LAYOUT.md)。

---

## 4. CBAP v1 协议面

CBAP v1 以本地 Unix socket 和 NDJSON 为主，提供：

```text
open / close
read / write / ioctl / poll
lease / release
estop / resume
stat / device_list
approval_list / approval_approve / approval_deny
admin_release / registry_reload
```

核心语义：

| 机制 | 语义 |
|---|---|
| **Capability** | 按 Agent 限制设备与操作权限；普通 Agent 默认没有 estop/admin |
| **Lease** | 每设备单 writer；FIFO 等待；TTL；显式释放 |
| **Fencing** | 换主后旧 owner 的写请求被拒绝 |
| **Idempotency** | 相同幂等键在窗口内不重复执行；缓存有 TTL 与容量上限 |
| **Approval** | 仅对策略配置的高风险动作启用；estop 不需要审批 |
| **Estop / resume** | estop 锁存；resume 走受限的管理员/操作员路径 |
| **Independent facts** | 验收读取独立设备/服务端事实，而非 Agent 自报字段 |
| **Audit** | append-only JSONL + 序号 + 哈希链 + checkpoint |

规范细节见 [`spec/cbap-v1.md`](spec/cbap-v1.md)。

---

## 5. 安全与证据模型

CPNC 不假设 Agent 可信，也不将“用户态工具返回成功”视为物理事实。

| 层面 | 已实现的控制 |
|---|---|
| 身份 | Unix socket 私有权限；peer UID 检查；token/operator token 分离；`O_NOFOLLOW` |
| 权限 | 设备 allowlist；read/write/lease/estop/admin 能力分离 |
| 并发 | 每设备租约、FIFO、fencing、在途请求限流 |
| 失败处理 | fail-closed；未知状态/参数/过期租约拒绝执行；异常显式审计 |
| 急停与恢复 | estop 无需 Agent 审批；console 不提供恢复端点；resume 需受限权限 |
| 审计 | JSONL hash chain；checkpoint；HMAC 可选；远端 ack 可选；写失败安全降级 |
| 设备隔离 | MCP 子进程环境 allowlist、rlimits、进程组清理、输出上限、manifest pin |
| 供应链与回归 | conformance、单元测试、静默异常扫描、secret scan、静态检查、依赖审计 |

完整控制项与残余风险见 [`docs/SECURITY-HARDENING.md`](docs/SECURITY-HARDENING.md)、[`docs/M1-Trust-Boundary.md`](docs/M1-Trust-Boundary.md)、[`docs/M2-Protocol-1.1.md`](docs/M2-Protocol-1.1.md)、[`docs/M3-Operator-Productization.md`](docs/M3-Operator-Productization.md) 与 [`docs/ENTERPRISE-CODE-REVIEW-2026-11-19.md`](docs/ENTERPRISE-CODE-REVIEW-2026-11-19.md)。

---

## 6. 参考实现与 Agent 适配

当前参考实现包括：

```text
kernel/                 CBAP Kernel：会话 / 租约 / 安全 / 急停 / 审计
console/                本地操作员控制台
spec/                   CBAP v1 与设备契约
drivers/                设备驱动与适配器
agents/                 Agent 子仓
tests/                  conformance、安全、MCP、native 与 body 测试
tools/                  conformance、故障注入、审计、扫描与验收工具
docs/                   协议文档、安全报告、评测记录与归档说明
```

当前活跃的 Agent 适配器：

| 适配器 | 设备 | 接入方式 |
|---|---|---|
| [`agents/cyberdyne`](agents/cyberdyne/) | Minecraft bot | CBAP adapter；native task stack/hand 为可选实现 |
| [`agents/mcp-mineflayer`](agents/mcp-mineflayer/) | Minecraft MCP | MCP stdio JSON-RPC |
| [`agents/mindcraft`](agents/mindcraft/) | Minecraft agent | state / prompt / stop |
| [`agents/voyager`](agents/voyager/) | Minecraft agent | state / exec / forward / say / stop |

历史工程记录与研究笔记已移至 [`archive/legacy-notes/`](archive/legacy-notes/)，不属于当前协议规范。

---

## 7. 评测与可复现性

基础一致性检查：

```bash
python3 tools/cbap_conformance.py --target fake
```

当前 CI 覆盖：

```text
Python compile
CBAP / CPNC tests
MCP tests
Native tests
Body tests
JS behavior tests
silent-exception ratchet
secret scan
ruff fatal rules
bandit high-severity gate
npm audit
```

当前参考实现的主要评测记录：

- 随机世界端到端验收（native adapter，清空背包、随机地点、服务端背包事实）：[`docs/NATIVE-RANDOM-ACCEPTANCE-2026-11-19.md`](docs/NATIVE-RANDOM-ACCEPTANCE-2026-11-19.md)
- 代码审查与残余风险：[`docs/ENTERPRISE-CODE-REVIEW-2026-11-19.md`](docs/ENTERPRISE-CODE-REVIEW-2026-11-19.md)
- MCP 相关审计与边界：[`docs/MCP-UPSTREAM-STATUS.md`](docs/MCP-UPSTREAM-STATUS.md)

必须保留的边界：

- 当前主要验证环境是 Minecraft 沙盒，不是通用真实机器人；
- CPNC 不声称解决 JEPA/表示学习或完整物理安全；
- 审计链不是硬件 root of trust；
- 历史报告是实验记录，不是当前规范条款。

---

## 8. 仓库结构

```text
kernel/       CBAP Kernel：会话 / 租约 / 安全 / 急停 / 审计
console/      本地操作员控制台：状态 / 租约 / facts / estop / 审计
spec/         CBAP v1 子协议与设备契约
drivers/      CBAP-D 驱动与设备适配
agents/       Agent 适配器子仓
body/         MC Body SDK 与 fake body
tests/        conformance / security / MCP / native / body / JS
tools/        工装与验收工具
docs/         协议文档、安全与评测记录、论文草稿
archive/      历史研究笔记与归档材料
```

---

## 9. 文档

完整索引见 [`docs/README.md`](docs/README.md)。

核心入口：

```text
NAMING.md                              命名层级与概念术语
spec/README.md                         协议规范入口
spec/cbap-v1.md                        CBAP v1 规范
docs/CPNC-PAPER-DRAFT-2026-11-19.md     论文工作草稿
docs/EVALUATION-PROTOCOL.md            评测协议、指标、故障矩阵与报告门槛
docs/SECURITY-HARDENING.md             安全加固与残余风险
docs/CBAP-参数手册.md                  协议/Kernel/驱动/Console 参数
docs/START-10MIN.md                    快速验证路径
docs/REPO_LAYOUT.md                    主仓/子仓/归档布局
```

---

## 10. 当前状态与限制

```text
参考实现：CBAP v1
源码发行版：v1.7.6
当前主要验证环境：Minecraft 1.21.1 沙盒
活跃 Agent 适配器：4
主仓定位：协议、Kernel、安全、审计、验证材料
```

限制：

```text
不提供物理安全保证
不解决感知、表示学习或通用规划
不把 Agent 自报结果作为验收事实
不将 Minecraft 特定行为视为通用协议语义
历史归档内容不构成当前规范
```

---

## 11. 引用、许可与贡献

- 论文工作草稿：`docs/CPNC-PAPER-DRAFT-2026-11-19.md`（尚未投稿；引用前请核对版本）
- 许可：MIT；第三方组件与补丁保留各自许可，见 [`LICENSE`](LICENSE)、[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) 与 [`TRADEMARKS.md`](TRADEMARKS.md)
- 安全披露：[`SECURITY.md`](SECURITY.md)
- 参与贡献：[`CONTRIBUTING.md`](CONTRIBUTING.md)
- 使用边界：[`DISCLAIMER.md`](DISCLAIMER.md) 与 [`LEGAL/`](LEGAL/)

本项目为研究性软件，按 **AS IS** 提供；Minecraft 是 Mojang Studios 的商标，本项目与 Mojang、Microsoft、NetEase 及所列第三方无官方关联。
