# 命名 / Naming

## 层级

```text
CPNC — Critical Protocol: NEKXSR Core / 临界协议：中枢核
└─ CBAP — Agent ↔ 设备控制子协议（当前 v1）
   ├─ CBAP-U：Agent 侧系统调用
   ├─ CBAP Kernel：租约 / 安全 / 审计 / 取消
   └─ CBAP-D：设备侧驱动 ABI
```

## 正式名称

| 项目 | 名称 |
|---|---|
| 项目 / 协议族中文全称 | 临界协议：中枢核 |
| 项目 / 协议族英文全称 | Critical Protocol: NEKXSR Core |
| 项目英文简称 | CPNC |
| 子协议 | CBAP |
| 视觉字标 | NEKXSRCORE |

CPNC 是一个实验性的、事实优先的控制面协议族。CBAP 是 CPNC 下的一个子协议，负责 Agent ↔ 设备控制面；
它不是一个“旧的兼容别名”，也不是 CPNC 的上一级名称。

## 旧名

**Cyberdyne Bridge** 是已停用的旧项目名。CBAP 这个缩写保留下来，作为
CPNC 子协议的代号；历史文档中的 “Cyberdyne Bridge Agent Protocol” 仅用于
解释缩写来源，不再作为项目名使用。

## 概念术语

这是 CPNC 当前统一使用的概念术语。不要把问题名当成协议名。

| 术语 | 英文 | 含义 |
|---|---|---|
| 验收坍缩 | acceptance collapse | 当验收谓词只读取 Agent 声明、或没有独立事实来源时，“永远返回 `ok`”成为最优策略的失效模式。它是问题，不是 CPNC 本身。 |
| 声明—事实缺口 | claim–fact gap | Agent 的声明与设备/服务端物理事实之间的差异。 |
| 事实优先控制面 | fact-grounded control plane | 只把独立设备/服务端事实作为验收依据的控制面。 |
| CPNC | Critical Protocol: NEKXSR Core | **实验性**协议族；研究并缓解物理世界智能体的验收坍缩。 |
| CBAP | Cyberdyne Bridge Agent Protocol | CPNC 下负责 Agent ↔ 设备控制面的子协议（v1）。 |
| 独立事实 | independent facts | 不由 Agent 自报、不能被 Agent 单独改写的设备/服务端事实。 |

正确说法：

```text
CPNC 是一个实验性的、事实优先的控制面协议族；
它针对验收坍缩（acceptance collapse）问题；
CBAP 是它下面的 Agent ↔ 设备控制子协议。
```

不要写成：

```text
CPNC 就是验收坍缩
CPNC 解决了所有验收问题
CPNC 解决了 JEPA / 表示学习
```

`审计`（audit）仍然专指安全与证据链意义上的审计；不要因为改概念框架就把
audit chain / 安全审计也改叫成“验收坍缩”。

## 技术命名

代码符号、环境变量、历史文件名继续使用 `CBAP` / `cbap`，因为它们属于
CBAP 子协议本身：

- 代码符号：`CBAPClient`、`CBAPError`、`CBAPHandAdapter`；
- 环境变量：`CBAP_*`；
- 线协议字段、内核参数、Unix socket 名称；
- 测试目录、历史契约文件与 Schema `$id`。

不要再写 `CBAP-U` / `CBAP-D` / `CBAP Kernel`；这些层的正确名称是
`CBAP-U` / `CBAP-D` / `CBAP Kernel`。

## 写作约定

- 中文首现：`临界协议：中枢核（CPNC）`。
- 英文首现：`Critical Protocol: NEKXSR Core (CPNC)`。
- 子协议首现：`CBAP 子协议（CPNC 下的 Agent ↔ 设备控制面）`。
- `NEKXSRCORE` 是视觉字标，不是正式英文全称。
- 英文全称使用半角冒号：`Critical Protocol: NEKXSR Core`。
