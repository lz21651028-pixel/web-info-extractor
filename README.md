# web-info-extractor

输入一个网页 URL，提取去除首尾空白的 `<title>`，以及按首次出现顺序去重的
绝对 HTTP/HTTPS 链接列表和数量。HTML 解析与网络获取分别实现，便于离线测试。

## 安装与运行

需要 Python 3.12+ 和 `uv`。在项目根目录恢复锁定的运行及开发依赖：

```text
uv sync
```

运行入口：

```text
uv run web-info-extractor <url>
```

2026-12-13 实际运行命令及完整输出如下，网页内容以后可能发生变化：

```text
uv run web-info-extractor https://example.com
Title: Example Domain
Links: 0
```

存在有效链接时，每条链接单独输出为 `- <绝对 URL>`。缺少标题时标题为空字符串；
没有有效链接时只输出 `Title:` 与 `Links: 0` 两行。

相对链接以最终响应 URL 为基准，使用 `urljoin` 转换。空链接、仅片段引用和
非 HTTP/HTTPS 链接会被过滤，完全相同的解析后 URL 只保留首次出现的位置。
请求设置 10 秒连接/读取超时；非 2xx 状态及 Requests 请求异常会报告到标准错误，
退出码为 1。参数数量不正确时打印用法并返回退出码 2。

## 自动化测试与覆盖率

```text
uv run pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing
```

33 项测试覆盖 HTML 解析、HTTP 获取与异常处理、命令入口和精确输出格式。
HTTP 请求均使用模拟响应，自动启用的测试夹具会拦截未模拟的真实 Requests 请求。
当前语句覆盖率为 100%（59/59），分支覆盖率为 100%（12/12），没有覆盖率排除行。

## 代码质量与提交检查

首次在本地检出项目后安装 Git 提交钩子：

```text
uv run pre-commit install
```

提交前执行：

```text
uv run ruff check .
uv run ruff format --check .
uv run pre-commit run --all-files
```

Ruff 行宽为 88，启用 E4、E7、E9、F 规则。两个本地 pre-commit hook 会在提交时
检查整个项目的 Lint 和 Format，文档提交也会运行；检查不会自动修改文件。
需要调整格式时执行 `uv run ruff format .`，随后重新执行检查和测试。

## 代码组织

- `src/web_info_extractor/core.py`：`PageInfo`、`FetchError`、纯解析函数
  `parse_html()` 和网络获取类 `WebInfoExtractor`。
- `src/web_info_extractor/cli.py`：命令入口 `main()`、文本输出及退出码。
- `tests/conftest.py`：模拟 HTTP 响应和真实请求拦截。
- `tests/test_core.py`、`tests/test_cli.py`：核心行为与命令入口测试。
- `AGENTS.md`：项目开发约定和验证流程。
