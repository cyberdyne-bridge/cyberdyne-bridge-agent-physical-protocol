# 事实优先的控制面：面向物理世界智能体的 CPNC 协议（实验性）

**工作草稿 v0.1 · 2026-11-19**

> 状态：这是可讨论的 system/position paper 草稿，不是投稿终稿。  
> 当前证据足以支撑“问题、协议、实现、初步端到端案例”，还不足以宣称完整的安全证明或通用机器人结论。

> **术语约定：** CPNC 是实验性、事实优先的控制面协议族；“验收坍缩（acceptance collapse）”是它针对的失效模式，不是 CPNC 本身。CBAP 是 CPNC 下的 Agent ↔ 设备控制子协议。详见 [`NAMING.md`](../NAMING.md)。

---

## 摘要

物理世界智能体的成功标准不能由智能体自己宣布。预测模型的低损失、Agent 返回的 `result.ok`，都只是代理指标：它们可以在物理事实没有改变时仍然“看起来成功”。最近围绕 JEPA 的公开讨论再次暴露了这个问题：一个表示可以在预测目标上达到最优，却丢弃控制真正需要的状态；一个策略可以内部自洽，却无法在真实世界完成目标。

本文提出**实验性协议族 CPNC（Critical Protocol: NEKXSR Core）**：把智能体的认知与设备的执行权威分开。Agent 只能提出动作；内核通过能力、租约、fencing token、审批和急停控制执行，并且只接受来自服务端/设备独立事实的验收结果。CPNC 下的 **CBAP（Cyberdyne Bridge Agent Protocol）** 子协议提供幂等命令、有界重放、失败关闭、哈希链审计，以及“只能急停、不能从控制台恢复”的操作边界。

本文形式化“声明—事实缺口”（claim–fact gap）和“验收坍缩”（acceptance collapse），给出 CPNC/CBAP 的设计不变量、参考实现和初步评测。CPNC 不解决表示学习；它规定的是任何 LLM、JEPA 或规则大脑在物理世界产生作用之前必须遵守的权威边界和证据边界。

**关键词：** 物理世界智能体；控制面；事实优先；验收坍缩；声明—事实缺口；租约；fencing；可审计性；JEPA；表示坍缩

---

## Abstract

Embodied agents increasingly act through heterogeneous tools and devices, but their success is often judged by agent-reported status or learned predictive representations. Both are proxies: a model can minimize prediction loss while discarding control-relevant state, and an agent can return `ok` while the physical device has not changed. Recent public debate around JEPA illustrates the same failure mode at the representation level: an embedding can be optimal for a predictive objective yet useless for control.

We present **CPNC (Critical Protocol: NEKXSR Core)**, a control-plane protocol that separates agent cognition from device authority. Agents propose actions; a kernel grants capabilities and leases with fencing tokens, enforces approvals and emergency stops, and accepts outcomes only from independent server/device facts. Its Agent–device subprotocol, **CBAP**, provides idempotent commands, bounded replay, fail-closed error handling, an append-only hash-chained audit log, and an operator console that can stop but not resume an agent.

We formalize the claim–fact gap and acceptance collapse, describe CPNC/CBAP design invariants, and report a reference implementation with conformance and adversarial tests and an initial end-to-end sandbox run in which a native agent builds a stone pickaxe from a cleared inventory at a random location, verified by server inventory rather than `result.ok`. CPNC does not solve representation learning. It defines the authority and evidence boundary required before an LLM, JEPA, or rule-based brain is allowed to affect the physical world.

---

## 1. 引言

### 1.1 问题

让语言模型或学习型 Agent 进入物理世界，常见做法是给它更多工具：MCP、机器人 SDK、游戏 API、设备驱动。工具调用让 Agent 能“做”，但没有自动回答一个更基本的问题：

> **谁有权做？做完之后，凭什么说事情真的发生了？**

在软件 Agent 中，错误通常表现为异常、空结果或错误日志。在物理世界中，错误可能表现为：重复开门、在错误坐标挖掘、把过期命令发给已经换主的设备、Agent 报告“已完成”而设备状态没有变化。此时，Agent 的自我报告和内部表示不能作为最终事实。

最近 JEPA 领域的讨论提供了一个清晰的类比：

- JEPA 预测的是表示，不是像素或 token；
- 编码器可能把所有输入映射到同一个表示，使预测损失完美，但表示没有信息（representation collapse）；
- 即使没有塌缩，一个在预测目标上全局最优的表示，也可能不保留控制所需的信息；
- 独立复现还发现，指标健康时编码器可能学到背景捷径，而不是任务主体。

我们不主张 CPNC 解决 JEPA；JEPA 是表示层的问题，CPNC 是执行层的问题。两者共享一个认识论结构：

```text
代理指标最优
    ≠
真实目标完成
```

在 JEPA 中是“预测损失低，但表示对控制无用”；在 CPNC 中是“Agent 说成功，但服务端事实没有改变”。

### 1.2 研究问题

本文关心：

> 当 Agent 的大脑可能出错、过时、过于自信，甚至被注入时，如何设计一个独立于大脑的控制面，使物理动作受权限约束、可停止、可审计，并且只能用设备事实验收？

### 1.3 主张

**Thesis：** 物理世界智能体的可靠性首先是一个 **权威与证据** 问题，而不只是表示学习或规划问题。大脑可以被替换；控制面不能被大脑替代。

具体而言：

1. Agent 是可错的提议者，不是事实来源；
2. Kernel 持有设备权威，而不是 Agent；
3. 验收必须读取独立于 Agent 声明的设备/服务端事实；
4. 失败必须 fail-closed，急停不需要 Agent 批准；
5. 恢复/解除急停必须经过受限的人类/管理员路径；
6. 所有关键动作必须留下可验证的审计链。

### 1.4 贡献

```text
C1. 问题抽象：提出声明—事实缺口（claim–fact gap）与验收坍缩（acceptance collapse）。
C2. 协议设计：CPNC 下的 CBAP v1，给出能力、租约、fencing、幂等、急停、审计和事实验收。
C3. 参考实现：Kernel、异构设备驱动、控制台、MCP 适配和 native Minecraft Agent。
C4. 初步评测：一致性/安全测试、故障注入、随机世界端到端案例，以及明确的失败和未完成项。
```

---

## 2. 背景与相关工作

### 2.1 预测表示与 JEPA

Joint Embedding Predictive Architecture（JEPA）通过预测被遮住部分的表示来学习世界结构。它的核心风险是表示坍缩：编码器输出常量时，预测任务可以完美完成，但下游任务没有可用信息。

SADL 等工作尝试从优化几何上修复坍缩；独立复现进一步表明，坍缩指标健康并不意味着表示保留了任务相关变量，尤其在自然背景和分布变化下。另有预印本给出数学反例：存在任务使输入本身允许高准确率，但每一个全局最优表示只允许低准确率；相同 loss 可以对应大量不同下游准确率。

这对 CPNC 的启发不是“用 JEPA 替换控制面”，而是：

> **任何代理指标都必须被独立 readout 校验；内部自洽不等于外部可用。**

### 2.2 Agent 工具协议

MCP 等协议解决了 Agent 如何发现和调用工具的问题，降低了工具接入成本。但它们通常不定义：

- 设备级能力与写入权限；
- 多 Agent 竞争时的 lease/fencing；
- 物理动作的幂等与重放边界；
- 独立于 Agent 的结果事实；
- 急停、审批、审计和恢复权限分离。

CPNC 不与 MCP 竞争：MCP 可以位于 CBAP-D 适配层之下，作为一个设备后端；CPNC 关心的是设备权威和控制面。

### 2.3 机器人中间件与安全运行时

ROS 等中间件解决进程通信、实时控制和设备抽象；安全运行时研究提供屏蔽、监控和回退。它们通常假设上层组件受信任，或者把安全约束写在控制器内部。

CPNC 的差异在于：**把“谁有权写”和“什么算完成”从 Agent 代码里提出来，放进独立内核协议。** 因此，即使 Agent 使用 LLM、JEPA、规则系统，甚至被攻击，控制面仍能限制其影响范围并留下证据。

### 2.4 能力、租约和审计

Capability、lease、fencing token、idempotency key、append-only audit 都是分布式系统中的成熟概念。CPNC 的贡献不是发明这些概念，而是把它们组合成一个面向物理 Agent 的最小控制面，并把 **independent facts** 作为协议一等公民。

---

## 3. 问题定义与威胁模型

### 3.1 声明与事实

设：

```text
c    = Agent 的声明（例如“我完成了”）
a    = Agent 提议的动作
f    = 来自设备/服务端的独立事实（例如 inventory、状态、时间戳）
Acc  = 验收谓词
```

理想情况：

```text
Acc(T, c, f)  只依赖任务 T 和独立事实 f；
              不允许把 c 当作 f；
              不允许 Agent 单方面把任务标成完成。
```

定义 **声明—事实缺口（claim–fact gap）**：Agent 声明与物理事实之间可能存在不可由 Agent 自身观测的差异。

定义 **验收坍缩（acceptance collapse）**：

> 如果验收谓词只读取 Agent 声明，或者不要求事实的独立来源，那么“永远返回 `ok`”就是一个最优策略；系统会坍缩成一个常量成功信号。

这与 JEPA 的 representation collapse 结构同构：不是模型变笨，而是优化目标允许一个无信息/无控制的解。

### 3.2 参与者与信任假设

```text
Agent（可错/可恶意/可被注入）
Kernel（执行控制面；假设未被攻破）
Driver（设备适配；可能失败或返回陈旧状态）
Device / Server（事实来源；假设在信任范围内）
Operator（可急停；恢复需要受限权限）
```

### 3.3 威胁模型

包含：

- Agent 谎报完成、重放旧命令、伪造状态；
- Agent 使用过期 lease 或越权能力；
- 设备拒绝、超时、断连、返回陈旧/不一致状态；
- 多个 Agent 竞争同一设备；
- 异常被静默吞掉，导致“无事发生”；
- 操作员误操作；
- 网络/传输层重放、截断、畸形帧。

不包含：

- 宿主 root、内核内存被攻破；
- 设备固件/硬件后门；
- 审计签名密钥泄露；
- 物理世界不可抗故障。

### 3.4 需求

```text
R1 Authority：没有有效能力/租约，不能写设备。
R2 Fencing：换主后旧 owner 不能继续写。
R3 Idempotency：同一幂等键重放不重复产生物理效果。
R4 Independent facts：验收不能只看 Agent 自报；必须有设备/服务端事实。
R5 Fail-closed / estop：不确定或危险时停止；急停不需要 Agent 批准。
R6 Audit：关键动作可追溯、不可悄悄改写；异常有显式记录。
R7 Replaceability：脑可替换；控制和证据面不能被脑吸收。
```

---

## 4. CPNC / CBAP 设计

### 4.1 三平面结构

```text
        ┌──────────────────────────────┐
        │            Agent             │
        │  LLM / JEPA / rules / planner│
        └──────────────┬───────────────┘
                       │ CBAP-U（意图、open/read/write/lease/estop）
        ┌──────────────▼───────────────┐
        │            Kernel            │
        │ capability / lease / fencing  │
        │ approvals / estop / audit     │
        │ independent facts             │
        └──────────────┬───────────────┘
                       │ CBAP-D（设备动作、状态、事实）
        ┌──────────────▼───────────────┐
        │            Driver            │
        │ MC / MCP / desktop / ...      │
        └──────────────┬───────────────┘
                       │
                 Device / Server
```

关键点：

- Agent 不能绕过 Kernel 直接写设备；
- Kernel 不吸收 Agent 的大脑/规划器；
- Driver 只做设备适配，不替 Agent 决定任务是否完成；
- Server/device facts 从执行链回流到验收层。

### 4.2 CBAP v1 动作面

CBAP 以 Unix socket/NDJSON 为主，提供：

```text
open / close
read / write / ioctl / poll
lease / release
estop / resume
stat / device_list
approval_list / approval_approve / approval_deny
admin_release / registry_reload
```

其中：

- **lease** 表示当前对设备的写权限；
- **fencing token** 单调递增，防止旧 owner 在换主后继续写；
- **idempotency key** 对写操作做去重与有界重放；
- **approval** 对高风险动作进行显式审批；
- **estop** 锁存安全状态，不需 Agent 同意；
- **resume** 不在普通 Agent 能力内，必须走受限的管理员/操作员路径；
- **console** 只提供只读状态和急停，不提供恢复端点。

### 4.3 事实通道

CPNC 不把 Agent 的 `payload.ok` 当成物理事实。事实来源包括：

- Kernel 的设备状态快照（带序号/时间）；
- Server/RCON/管理面查询结果；
- Driver 的健康和观测回执；
- 独立探针/传感器读数。

验收谓词必须说明它读取哪些事实，以及这些事实是否可能被 Agent 改写。

### 4.4 审计与失败关闭

- 审计为 append-only JSONL，带序号和哈希链；
- 跨进程写入使用文件锁，重新读取尾部哈希；
- 审计写失败触发安全降级，而不是继续假装成功；
- 内部请求异常写 `request_exception` 审计（traceback 只留在服务端）；
- 远端审计失败暴露 `remote_status()`，并产生显式告警；
- 错误路径显式化，静默异常要有基线，不允许新增。

### 4.5 控制台与恢复边界

操作台的设计原则：

```text
可以看
可以急停
不能从 Web 控制台恢复
恢复/解除急停需要管理员权限路径
```

这条边界防止“Web 层被攻破/误点一下就把急停解掉”，也符合“estop 无需审批，resume 必须人来”的安全不对称。

---

## 5. 形式化核心（草稿）

### 5.1 状态与转移

设系统状态为 `S = (K, D)`，其中 `K` 是 Kernel 状态，`D` 是设备状态。Agent 只能提交动作提议 `a`，Kernel 根据：

```text
capability(session, device, op)
lease(device, session, fencing)
policy(device, action)
approval(device, action)
```

决定是否发给 Driver。

### 5.2 设计不变量

```text
I1 Authority：没有有效能力/租约，不产生写副作用。
I2 Fencing：fencing token 小于当前值的写请求被拒绝。
I3 Idempotency：同一 (agent, device, key) 在重放窗口内的已完成结果
   返回原结果，不重复执行；窗口有 TTL 和容量上限。
I4 Fact independence：验收谓词不把 Agent 自报字段作为唯一事实。
I5 Fail-closed：未知异常、审计失败、过期 lease 和安全锁存都进入
   拒绝/停止状态，而不是继续执行。
I6 Evidence：关键动作有可验证审计记录；异常有显式事件。
```

这些是设计不变量和测试目标，不是本文声称已完成的机器证明。

### 5.3 Acceptance collapse

如果 `Acc` 只看 `c`，那么对任意任务，常量 `c = ok` 都可以最大化“验收通过率”。因此：

```text
当验收函数不读取独立事实时，
系统存在一个无信息的、恒成功的退化解。
```

CPNC 通过协议约束排除这个退化解：Agent 没有写权限、没有事实源、不能自行恢复急停；即使它输出常量 `ok`，Kernel 仍会拒绝无 lease 的写入，并只从设备事实验收。

---

## 6. 参考实现

当前参考实现包括：

```text
kernel/legacy_runtime/      CBAP Kernel、审计、安全策略、客户端
drivers/mc/                 Minecraft hand 驱动
drivers/mcp_device/         MCP 设备适配
console/                    本地操作台（只读 + estop，无 resume）
agents/cyberdyne/           native brain、task stack、hand
tests/                      CBAP / MCP / native / body / JS 测试
```

已实现的控制包括：

- CBAP 默认执行路径；legacy 需要显式开关；
- Unix socket 私有权限、peer UID 检查、token/operator token；
- capability policy、lease、fencing、审批、急停；
- 相同命令幂等去重、不同命令排队、`max_inflight`；
- 错误 facts 回传（例如障碍自愈需要的 `先挖`）；
- 审计链、哈希检查、跨进程锁、远端审计状态；
- 静默异常扫描器与 CI baseline；
- Node 语法检查、JS 行为测试、Python 静态检查、依赖审计和 secret scan。

---

## 7. 初步评测

### 7.1 当前测试结果

```text
CBAP/CPNC: 139 tests OK
MCP:        27 tests OK
Native:      7 tests OK
Body:       17 tests OK
JS:          3 tests OK
```

CI 还执行：

```text
Python compile
静默异常 ratchet
secret scan
ruff fatal rules
bandit high-severity gate
npm audit
Node syntax
JS behavior tests with coverage
```

### 7.2 End-to-end 随机世界案例

设置：

```text
Minecraft 1.21.1, local server
native brain/task stack/hand（legacy native path）
m7.memory_enable=false
/clear DeepSeek
/give DeepSeek cooked_beef 64
/spreadplayers -> [104, 77, 773]
mintstart 发送聊天：“做个石镐”
```

服务端事实（不是 `result.ok`）：

```text
/data get entity DeepSeek Inventory
```

观察到：

```text
dark_oak_log 5
dark_oak_planks 3
wooden_pickaxe 1
dirt 6
cooked_beef 64
stone_pickaxe 1
```

native 日志：

```text
[22:29] 干完了：常识：stone_pickaxe。
```

### 7.3 本次实际修复的失败模式

放置工作台时，计划目标落在树冠里，手返回：

```text
那里不是空的（是 dark_oak_leaves）
```

旧逻辑直接失败，任务卡死。修复后：

1. 先在 ±2 格找“空气 + 下面有地”的替代位；
2. 找不到再返回结构化 `先挖` 字段，让障碍自愈先挖掉挡路方块并重试。

这个例子说明：**控制面会正确报告失败，但只报告失败还不够；Agent/Driver 仍需要把失败结构化成可恢复的动作。** 这也是为什么 CPNC 不吸收大脑：设备事实和任务恢复策略必须分层。

### 7.4 尚未完成的评测

这篇草稿还没有完成投稿级评测：

```text
多次随机种子/随机位置的成功率（当前是 1 次案例）
直接工具调用/result.ok 验收的对照组
无 lease/fencing 的对照组
成体系的故障注入矩阵
真实机器人或第二个独立物理设备
审计开销和延迟基准
```

因此，本稿适合作为 workshop/position draft；正会投稿需要补齐上面的实验。

---

## 8. 讨论

### 8.1 CPNC 解决什么

```text
Agent 越权写入
多 Agent 竞争
旧 owner 继续写
重复执行
急停/恢复权限混淆
静默失败
审计缺失
把 Agent 的自我报告当成物理事实
```

### 8.2 CPNC 不解决什么

```text
感知与表示学习
JEPA 的 collapse / shortcut / control-irrelevant optimum
通用规划的正确性
物理世界的传感器噪声和硬件故障
宿主 root/固件/签名密钥被攻破
```

CPNC 的价值不是“让大脑变对”，而是“让大脑的错误以可检测、可停止、可审计的方式发生”。

### 8.3 和 JEPA 的关系

JEPA 是表示层的预测架构；CPNC 是执行层的权威与证据协议。两者可以组合：

```text
JEPA / LLM / rules -> 提出动作与计划
CPNC/CBAP          -> 授权、执行、事实验收、审计
```

但组合时有一个硬约束：

> 预测表示不能作为设备事实；未来模型/规划器再强，也必须经过 CPNC 的事实验收。

---

## 9. 局限与伦理

1. 当前只在 Minecraft 沙盒和少量适配器上验证，不能外推到通用机器人。
2. 随机世界验收用的是 native legacy path，不是 CBAP 全链；CBAP 还缺同等级的随机端到端实验。
3. 安全依赖 Kernel、Driver、设备/服务端和审计密钥的信任假设；不是硬件 root of trust。
4. 形式化部分给出设计不变量和反例结构，尚未给出完整的安全证明。
5. 静默异常基线仍非零：当前 710 total / 461 pure_silent，其中 69 处属于主链红线；这是已知工程债，不应隐藏。
6. 公开的 sandbox 数据可能包含世界状态、调试日志；部署时应脱敏和轮转。

---

## 10. 结论

物理世界智能体需要的不只是一个更强的脑，还需要一个**独立于脑的控制面**。JEPA 的讨论提醒我们：代理指标可以在真实目标失败时仍然最优；CPNC 的实践表明，物理执行必须把权限、租约、幂等、急停、审计和独立事实放进协议，而不是交给 Agent 的自我报告。

CPNC/CBAP 不解决表示学习，也不保证所有物理安全；它规定了一个清晰的边界：

```text
大脑可以猜
控制面必须授权
物理世界必须给事实
审计必须留下证据
```

---

## 参考文献（草稿，后续补规范引用格式）

1. Yann LeCun. *A Path Towards Autonomous Machine Intelligence.* 2022.
2. Junhan Sun et al. *SADL: On the Demand-Supply Geometry of Representation Collapse.* arXiv:2611.21596, 2026.
3. TianHao Chen. *Why JEPA and LeJEPA Can Fail at Every Global Optimum: A Mathematical Impossibility Result for Predictive Representation Learning.* arXiv:2612.26987, 2026.
4. Qiming Bao. *SADL fixes JEPA collapse on one task. With natural backgrounds, the encoder can learn the background instead.* 2026. https://14h034160212.github.io/blog/sadl-jepa-collapse-test.html
5. Douglas Mun. *Ghost in the Latent Space: the “JEPA solved” claim.* CTI report v1.2, 2026.
6. Model Context Protocol. Specification (MCP).
7. ROS 2 documentation / robot middleware literature.
8. Lamport et al.; fencing tokens / lease-based distributed systems literature（待补正式引用）.
9. CPNC/CBAP repository docs, conformance tests, and audit report: `docs/ENTERPRISE-CODE-REVIEW-2026-11-19.md`, `docs/NATIVE-RANDOM-ACCEPTANCE-2026-11-19.md`.
