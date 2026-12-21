# agent-collaboration-sandbox

## text_stats.py — 文本统计 CLI（Issue #3）

统计文本的字符数、单词数和行数，以 JSON 格式输出到 stdout。
仅使用 Python 标准库，无第三方依赖。

统计口径：

- `characters`：Python 字符串长度，包含空白字符和换行符
- `words`：按照 `str.split()` 进行空白分隔
- `lines`：按照 `str.splitlines()` 计算行数，空文本为 0 行
- `--file` 以 `newline=""` 读取，CRLF/CR/LF 按文件原始字节保留、不做换行归一化，
  因此相同内容下 `--file` 与 `--text` 的统计结果一致（例如文件 `a\r\nb` 为 4 字符）
- 文件按 `utf-8`（非 `utf-8-sig`）解码：如文件带 UTF-8 BOM，BOM 计为 1 个字符
- 文本以 `-` 开头时用 `--text=-xxx` 形式传入，避免被解析为命令行选项

`--text` 和 `--file` 必须且只能指定其中一个；成功时结果输出至 stdout，
错误信息输出至 stderr 并以非零退出码退出。

### 用法

```bash
# 直接输入文本
python text_stats.py --text "Hello World"
# {"characters": 11, "words": 2, "lines": 1}

# 读取 UTF-8 文本文件
python text_stats.py --file sample.txt
```

### 测试

```bash
python -m unittest discover -v
```
