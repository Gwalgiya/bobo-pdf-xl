# bobo-pdf-XL

为集中处理数千份研究报告设计的批量 PDF 工作流。用可靠的文字层提取正文与财务表，将扫描和困难版面送 OCR 复读，验收后向 wiki-llm 交付带有原页证据的 Markdown。

[阅读完整工作流](WORKFLOW.md)

| 中文海报 | English poster |
|:---:|:---:|
| [![bobo-pdf-XL 中文海报，展示从研究报告到可溯源知识库的处理流程](docs/posters/bobo-pdf-xl-zh.webp)](docs/posters/bobo-pdf-xl-zh.webp?raw=true) | [![bobo-pdf-XL English poster showing how research PDFs become a traceable wiki](docs/posters/bobo-pdf-xl-en.webp)](docs/posters/bobo-pdf-xl-en.webp?raw=true) |

## 当前可运行的内容

| 入口 | 用途 |
|---|---|
| `preflight.py` | 本地递归清点 PDF，输出相对路径、SHA-256、重复关系、可读页数及异常状态。 |
| `check_geometry.py` | 用虚构 PDF 检查四种旋转方向与一个局部裁图的证据坐标映射。 |

本次发布的是工作流规范与两个离线参考程序。完整 OCR 调度、关键字段双通道比对、SQLite 租约和 wiki 发布接口的实施与验收要求见工作流文档。

## 快速验证

使用 Python 3.11 或更高版本。在仓库根目录运行：

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python preflight.py --demo
python check_geometry.py
```

演示会生成两份内容相同的虚构文件，预期得到两个输入、一份重复件、一个唯一可读页。坐标回归成功时正常退出。两个程序均在本机运行，无须 API 密钥。

清点自己的目录时，将结果保存在公开仓库之外：

```sh
python preflight.py --input /path/to/reports > /path/to/private-inventory.json
```

清单包含文件名与内容指纹，属于批次运行数据。接入云 OCR 时，通过环境变量或本地凭据管理器提供密钥。原 PDF、OCR 原始响应、运行数据库和审计日志留在私有工作目录。
