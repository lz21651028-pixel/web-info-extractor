# web-info-extractor

输入一个网页 URL，提取去除首尾空白的 `<title>`，以及按首次出现顺序去重的
绝对 HTTP/HTTPS 链接列表和数量。HTML 解析与网络获取分别实现，便于离线测试。

## 安装与运行

需要 Python 3.12+ 和 `uv`。在项目根目录恢复锁定的运行及开发依赖：

```text
uv sync --locked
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

## 构建与独立安装

在仓库根目录运行 `uv build`。`uv_build` 先生成源码分发包
`dist/web_info_extractor-0.1.0.tar.gz`，再从中构建
`dist/web_info_extractor-0.1.0-py3-none-any.whl`。构建目录不提交到 Git。

用新目录验证分发包。以下 PowerShell 命令从仓库根目录开始，在上一级运行验证。
脚本会检查导入路径是否属于新环境，再用固定 HTML 核对标题、链接顺序、相对地址和去重。
安装依赖时需要联网，解析验证本身不联网。

```powershell
uv build
Set-Location ..
uv venv --python 3.12 wheel-check
uv pip install --python wheel-check\Scripts\python.exe web-info-extractor\dist\web_info_extractor-0.1.0-py3-none-any.whl
.\wheel-check\Scripts\python.exe -I web-info-extractor\scripts\verify_wheel.py
Set-Location web-info-extractor
```

Linux 上将 `Scripts\python.exe` 换成 `bin/python`，路径分隔符改用 `/`。
验证成功时第二行应为

```text
PageInfo(title='Lab & Notes', links=('https://example.test/a', 'https://example.test/day/b'))
```

## 用 Docker 复现测试

在装有可用 Linux 容器引擎的电脑上，从仓库根目录执行

```sh
docker build -t web-info-extractor:0.1.0 .
docker images web-info-extractor
docker run --rm web-info-extractor:0.1.0
```

[Dockerfile](Dockerfile) 使用 Python 3.12 slim 和固定版本的 uv。先安装锁文件中的
第三方包与开发依赖，再复制源码、安装项目，最后加入全部测试。
[.dockerignore](.dockerignore) 限制构建上下文，排除宿主机虚拟环境、版本库和缓存。
默认运行 `uv run --no-sync pytest -q`，失败时容器返回非零状态。
可额外执行 `docker run --rm --network none web-info-extractor:0.1.0` 检查离线行为。

| 交付目的 | 选择 | 接收方还需准备什么 |
| --- | --- | --- |
| 在自己的程序中导入解析函数，或安装命令行入口 | Wheel | 兼容的 Python 和安装器，按元数据安装运行依赖 |
| 审阅或重新构建分发包 | sdist | Python、构建后端和构建所需的依赖 |
| 在同一 Linux 用户空间复现测试 | 本项目的 Docker 镜像 | 兼容平台的容器引擎。镜像已带解释器、锁定依赖及测试，共享宿主内核 |

## 持续集成

[CI 工作流](.github/workflows/ci.yml) 在 push 和 pull_request 事件触发。
GitHub 托管的 Ubuntu Runner 恢复锁定环境，执行 pytest 与分支覆盖率统计、
Ruff Lint 和 Format，构建两种 Python 分发包并在新环境验证 Wheel。
随后构建镜像、断网运行测试容器。成功时可在对应运行页面的 Artifacts 区域
下载 `web-info-extractor-dist`，其中应含 Wheel 与 sdist。工作流不发布镜像或上传到 PyPI。
