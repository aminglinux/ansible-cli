# Ansible CLI 工具

一个基于原 MCP 服务器的命令行工具，可以直接通过命令行管理 Ansible 操作，无需通过 MCP 服务。

## 功能特性

- 📦 **Inventory 管理** - 查看 inventory 主机组结构
- 🖥️ **主机列表** - 列出所有主机
- ✅ **Playbook 验证** - 验证 playbook 语法
- 🏓 **Ping 测试** - 测试主机连通性
- 🚀 **Ad-hoc 命令** - 执行 ad-hoc Ansible 命令
- 📋 **Playbook 执行** - 执行 playbook 文件
- 📄 **Playbook 生成** - 生成 playbook 文件
- 📊 **版本信息** - 查看 Ansible 版本信息

## 安装

### 先决条件

1. **Python 3.7+**
2. **Ansible** - 需要提前安装
   ```bash
   # Ubuntu/Debian
   sudo apt update && sudo apt install ansible
   
   # CentOS/RHEL
   sudo yum install ansible
   
   # macOS
   brew install ansible
   
   # pip (Python 包管理器)
   pip install ansible
   ```

### 从源码安装

```bash
# 克隆仓库
git clone https://github.com/aminglinux/ansible-cli.git
cd ansible-cli

# 安装依赖
pip install -e .
```

### 直接使用（无需安装）

```bash
python3 -m ansible_cli.cli --help
```

### 验证安装

```bash
# 检查 Ansible 是否安装
ansible --version

# 检查 Ansible CLI 是否安装
ansible-cli --version

# 运行简单测试
ansible-cli inventory list
ansible-cli version
```

## 使用示例

### 查看帮助
```bash
ansible-cli --help
```

### 列出 inventory
```bash
ansible-cli inventory list
```

### 列出所有主机
```bash
ansible-cli hosts list
```

### Ping 测试所有主机
```bash
ansible-cli ping
```

### 验证 playbook 语法
```bash
ansible-cli playbook validate site.yml
```

### 执行 ad-hoc 命令
```bash
ansible-cli ad-hoc "web01" "shell" "uptime"
```

### 执行 playbook
```bash
ansible-cli playbook run site.yml
```

### 生成 playbook
```bash
ansible-cli playbook generate install_nginx.yml
# 然后按照提示输入 playbook 内容
```

### 查看 Ansible 版本
```bash
ansible-cli version
```

## 配置

默认使用 `inventory.ini` 文件作为 inventory，可以通过 `--inventory` 参数指定其他文件。

```bash
ansible-cli --inventory /path/to/inventory.ini <command>
```

## 项目结构

```
ansible-cli/
├── ansible_cli/
│   ├── __init__.py
│   ├── cli.py          # 主 CLI 入口
│   ├── commands/       # 命令模块
│   │   ├── __init__.py
│   │   ├── inventory.py
│   │   ├── hosts.py
│   │   ├── ping.py
│   │   ├── adhoc.py
│   │   ├── playbook.py
│   │   └── version.py
│   └── utils.py        # 工具函数
├── setup.py
├── requirements.txt
└── README.md
```

## 依赖

- Python 3.7+
- Ansible（需要提前安装）
- click >= 8.0.0
- rich >= 10.0.0

## 从 MCP 迁移

原 MCP 服务器提供的 API 与 CLI 命令对应关系：

| MCP API | CLI 命令 |
|---------|----------|
| `/tools/list_inventory` | `ansible-cli inventory list` |
| `/tools/list_hosts` | `ansible-cli hosts list` |
| `/tools/validate_playbook` | `ansible-cli playbook validate` |
| `/tools/ping_hosts` | `ansible-cli ping` |
| `/tools/run_ad_hoc` | `ansible-cli ad-hoc` |
| `/tools/get_ansible_version` | `ansible-cli version` |
| `/tools/generate_playbook` | `ansible-cli playbook generate` |
| `/tools/run_playbook` | `ansible-cli playbook run` |

## 许可证

MIT