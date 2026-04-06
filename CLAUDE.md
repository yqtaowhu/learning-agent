# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目结构

```
src/agent/
├── __init__.py    # Agent 导出
├── client.py      # Claude API 客户端
├── core.py        # Agent ReAct 主循环
├── memory.py      # 短期记忆（会话）+ 长期记忆（持久化 ~/.learning_agent/memory.json）
├── prompts.py     # 系统提示词
├── tools.py       # 工具定义：bash, read_file, write_file
└── __main__.py    # 入口点
```

## 常用命令

```bash
# 安装项目（含开发依赖）
pip install -e ".[dev]"

# 运行 Agent（交互式）
python -m agent

# 运行测试
pytest

# 代码检查
ruff check .

# 代码格式化
ruff format .
```

## 技术栈

- Python 3.10+
- Claude API (anthropic SDK)
- ReAct 推理模式
- pytest 测试框架
- ruff 代码检查和格式化

## 核心架构

Agent 使用 ReAct (Reasoning + Acting) 循环：
1. 接收用户输入
2. 调用 Claude API（携带工具定义）
3. 如果需要工具调用 → 执行工具 → 观察结果 → 继续循环
4. 如果是文本回复 → 返回给用户
