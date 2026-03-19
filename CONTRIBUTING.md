# Contributing to ScreenLog.py 🤝

感谢你对 ScreenLog.py 项目感兴趣！我们欢迎所有形式的贡献。

## 📋 目录

- [行为准则](#行为准则)
- [如何贡献](#如何贡献)
- [开发环境设置](#开发环境设置)
- [代码规范](#代码规范)
- [提交规范](#提交规范)
- [Pull Request 流程](#pull-request-流程)

---

## 行为准则

请阅读并遵守我们的行为准则。我们致力于提供友好、安全和受欢迎的环境。

---

## 如何贡献

### 🐛 报告 Bug

1. 在 [Issues](https://github.com/huangxiding-creator/ScreenLog/issues) 中搜索是否已有相同问题
2. 如果没有，创建新 Issue，包含：
   - 清晰的标题和描述
   - 复现步骤
   - 期望行为 vs 实际行为
   - 系统环境（OS、Python 版本等）
   - 相关日志或截图

### 💡 提出新功能

1. 在 Issues 中描述你的想法
2. 等待维护者反馈
3. 获得批准后开始实现

### 🔧 提交代码

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

---

## 开发环境设置

### 1. 克隆仓库

```bash
git clone https://github.com/huangxiding-creator/ScreenLog.git
cd ScreenLog
```

### 2. 创建虚拟环境

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt  # 开发依赖
```

### 4. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，添加你的 API 密钥
```

### 5. 运行测试

```bash
python -m pytest tests/ -v --cov=.
```

---

## 代码规范

### Python 代码风格

- 遵循 [PEP 8](https://pep8.org/) 规范
- 使用 [Black](https://black.readthedocs.io/) 格式化代码
- 使用类型提示 (Type Hints)

```python
# 好的示例
def capture_screenshot(output_dir: str, quality: int = 85) -> Optional[str]:
    """Capture a screenshot and save to the specified directory.

    Args:
        output_dir: Directory to save the screenshot
        quality: JPEG quality (1-100)

    Returns:
        Path to the saved screenshot, or None if failed
    """
    pass
```

### 文档字符串

使用 Google 风格的文档字符串：

```python
def analyze_activity(screenshots: List[str]) -> Dict:
    """Analyze user activity from screenshots.

    Args:
        screenshots: List of screenshot file paths

    Returns:
        Dictionary containing:
            - activities: List of detected activities
            - summary: Work summary text
            - tags: List of relevant tags

    Raises:
        ValueError: If screenshots list is empty
    """
    pass
```

### 测试要求

- 所有新功能必须有测试
- 测试覆盖率不应低于 80%
- 使用 pytest 框架

```python
# tests/test_capture.py
def test_screenshot_capture():
    """Test screenshot capture functionality."""
    capture = ScreenCapture(output_dir="test_output")
    result = capture.capture()
    assert result is not None
    assert os.path.exists(result)
```

---

## 提交规范

使用 [Conventional Commits](https://www.conventionalcommits.org/) 规范：

```
<type>(<scope>): <description>

[optional body]

[optional footer(s)]
```

### 类型 (type)

- `feat`: 新功能
- `fix`: Bug 修复
- `docs`: 文档更新
- `style`: 代码格式（不影响功能）
- `refactor`: 重构
- `test`: 测试相关
- `chore`: 构建/工具相关

### 示例

```
feat(capture): add multi-monitor support

- Detect all connected monitors
- Capture from primary monitor by default
- Add config option to select monitor

Closes #123
```

---

## Pull Request 流程

1. **确保测试通过**
   ```bash
   python -m pytest tests/ -v
   ```

2. **更新文档**
   - 更新 README.md（如有必要）
   - 添加/更新代码注释

3. **创建 PR**
   - 清晰描述更改内容
   - 关联相关 Issue
   - 等待代码审查

4. **代码审查**
   - 响应审查意见
   - 进行必要的修改

5. **合并**
   - 维护者会在审查通过后合并

---

## 项目结构

```
ScreenLog/
├── ScreenLog.py           # 主程序
├── config.yaml            # 配置文件
├── requirements.txt       # 生产依赖
├── requirements-dev.txt   # 开发依赖
├── tests/                 # 测试目录
│   ├── test_capture.py
│   ├── test_analysis.py
│   └── test_generator.py
├── docs/                  # 文档目录
├── templates/             # HTML 模板
└── assets/                # 资源文件
```

---

## 联系方式

- GitHub Issues: [提交问题](https://github.com/huangxiding-creator/ScreenLog/issues)
- GitHub Discussions: [参与讨论](https://github.com/huangxiding-creator/ScreenLog/discussions)

---

再次感谢你的贡献！🎉
