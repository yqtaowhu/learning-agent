# Learning Agent

基于 Claude API 的 Python 智能体，采用 ReAct（Reasoning + Acting）模式实现任务执行。

## 特性

- **ReAct 循环**：对任务进行推理并迭代执行操作
- **工具调用**：通过 Claude API 执行 bash 命令、读写文件
- **记忆系统**：短期会话记忆 + 长期持久化记忆
- **交互式命令行**：易于使用的 CLI 界面

## 项目架构

```
src/agent/
├── __init__.py    # 包导出
├── client.py      # Claude API 客户端
├── core.py        # Agent ReAct 循环
├── memory.py      # 短期记忆 + 长期记忆
├── prompts.py     # 系统提示词
├── tools.py       # 工具定义（bash, read_file, write_file）
└── __main__.py    # 入口点
```

## 安装

```bash
pip install -e ".[dev]"
```

## 配置

创建 `.env` 文件并配置 API 凭证：

```bash
ANTHROPIC_AUTH_TOKEN=your_api_key_here
ANTHROPIC_BASE_URL=optional_custom_base_url  # 可选
```

## 使用

```bash
# 交互式运行
python -m agent
```

输入 `exit` 或 `quit` 结束会话。

## 开发

```bash
# 运行测试
pytest

# 代码检查
ruff check .

# 代码格式化
ruff format .
```

## 技术栈

- Python 3.10+
- Claude API (Anthropic SDK)
- ReAct 推理模式
- pytest + ruff
