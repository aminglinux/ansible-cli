# Ansible CLI 安装指南

这个文档将指导您完成 Ansible CLI 工具的安装和配置。

## 1. 系统要求

- **操作系统**: Linux, macOS, Windows (WSL2 推荐)
- **Python**: 3.7 或更高版本
- **Ansible**: 2.9 或更高版本
- **内存**: 至少 2GB RAM
- **磁盘空间**: 至少 100MB 可用空间

## 2. 安装 Ansible

### Linux (Ubuntu/Debian)
```bash
# 更新包列表
sudo apt update

# 安装 Ansible
sudo apt install ansible

# 验证安装
ansible --version
```

### Linux (CentOS/RHEL)
```bash
# 安装 EPEL 仓库
sudo yum install epel-release

# 安装 Ansible
sudo yum install ansible

# 验证安装
ansible --version
```

### macOS
```bash
# 使用 Homebrew
brew install ansible

# 验证安装
ansible --version
```

### 使用 pip (跨平台)
```bash
# 使用 pip 安装
pip install ansible

# 或者使用 pip3
pip3 install ansible

# 验证安装
ansible --version
```

## 3. 安装 Ansible CLI 工具

### 从源码安装
```bash
# 克隆仓库
git clone https://github.com/aminglinux/ansible-cli.git
cd ansible-cli

# 安装工具和依赖
pip install -e .

# 或者使用 pip3
pip3 install -e .
```

### 安装选项
```bash
# 仅安装生产依赖
pip install -e . --no-deps

# 在虚拟环境中安装
python -m venv venv
source venv/bin/activate
pip install -e .
```

## 4. 验证安装

### 检查所有组件
```bash
# 检查 Ansible
ansible --version

# 检查 Python
python --version

# 检查 Ansible CLI
ansible-cli --version
```

### 运行简单测试
```bash
# 显示帮助
ansible-cli --help

# 测试 inventory 命令
ansible-cli inventory list

# 测试版本命令
ansible-cli version

# 测试 help 命令
ansible-cli inventory --help
ansible-cli playbook --help
```

## 5. 故障排除

### 常见问题 1: "ansible: command not found"
```
解决: 确保 Ansible 已正确安装并在 PATH 中
检查:
  which ansible
  echo $PATH
  ansible --version
```

### 常见问题 2: "ModuleNotFoundError: No module named 'click'"
```
解决: 安装缺失的依赖
  pip install click rich
  # 或重新安装
  pip install -e .
```

### 常见问题 3: "ansible-cli: command not found"
```
解决: 检查 Python 和 pip 安装
  1. 确认安装完成: pip list | grep ansible-cli
  2. 检查 Python 路径: which python3
  3. 重新安装: pip uninstall ansible-cli && pip install -e .
```

### 常见问题 4: Permission denied
```
解决: 使用虚拟环境或修改权限
  1. 使用虚拟环境:
     python -m venv venv
     source venv/bin/activate
     pip install -e .
  
  2. 使用用户安装:
     pip install --user -e .
```

## 6. 配置

### 设置 inventory 文件
```bash
# 默认 inventory.ini
cat > inventory.ini << 'EOF'
[webservers]
web01 ansible_host=192.168.1.101
web02 ansible_host=192.168.1.102

[local]
localhost ansible_connection=local
EOF

# 测试 inventory
ansible-cli inventory list
```

### 环境变量配置
```bash
# 添加到 ~/.bashrc 或 ~/.zshrc
export ANSIBLE_INVENTORY="$HOME/ansible/inventory.ini"
export ANSIBLE_CONFIG="$HOME/ansible/ansible.cfg"
export ANSIBLE_FORCE_COLOR="true"
export ANSIBLE_HOST_KEY_CHECKING="false"

# 使配置生效
source ~/.bashrc
```

### 创建别名
```bash
# 添加到 ~/.bashrc 或 ~/.zshrc
alias acli="ansible-cli"
alias ainv="ansible-cli inventory list"
alias aping="ansible-cli ping"
alias aexec="ansible-cli ad-hoc"
alias aplay="ansible-cli playbook"
alias acheck="ansible-cli playbook validate"

# 使别名生效
source ~/.bashrc
```

## 7. 快速开始

### 第一步: 创建测试环境
```bash
# 创建测试目录
mkdir -p ~/ansible-test
cd ~/ansible-test

# 创建基本的 inventory
cat > inventory.ini << 'EOF'
[local]
localhost ansible_connection=local
EOF

# 创建测试 playbook
cat > test.yml << 'EOF'
---
- name: 测试 playbook
  hosts: local
  tasks:
    - name: 显示信息
      debug:
        msg: "Ansible CLI 安装成功!"
EOF
```

### 第二步: 测试命令
```bash
# 测试 inventory
ansible-cli inventory list

# 测试 playbook 验证
ansible-cli playbook validate test.yml

# 测试 playbook 执行
ansible-cli playbook run test.yml

# 测试 ad-hoc 命令
ansible-cli ad-hoc "localhost" "shell" "echo 'Hello Ansible CLI'"
```

### 第三步: 探索更多功能
```bash
# 查看所有命令
ansible-cli --help

# 查看特定命令帮助
ansible-cli inventory --help
ansible-cli playbook --help
ansible-cli ad-hoc --help

# 生成新的 playbook
ansible-cli playbook generate myplaybook.yml
```

## 8. 卸载

### 卸载 Ansible CLI
```bash
# 卸载包
pip uninstall ansible-cli

# 删除源码目录 (可选)
cd ..
rm -rf ansible-cli
```

### 卸载 Ansible
```bash
# Ubuntu/Debian
sudo apt remove ansible

# CentOS/RHEL
sudo yum remove ansible

# macOS
brew uninstall ansible

# pip
pip uninstall ansible
```

## 9. 获取帮助

### 文档资源
- [项目 README](README.md) - 基本使用说明
- [使用示例](USAGE_EXAMPLES.md) - 详细命令示例
- [GitHub Issues](https://github.com/aminglinux/ansible-cli/issues) - 报告问题

### 命令行帮助
```bash
# 查看完整帮助
ansible-cli --help

# 查看命令组帮助
ansible-cli inventory --help
ansible-cli playbook --help
ansible-cli ad-hoc --help

# 查看特定命令帮助
ansible-cli inventory list --help
ansible-cli playbook run --help
```

### 测试安装状态
```bash
# 运行安装测试脚本
python3 simple_test.py

# 验证功能完整性
python3 -c "from ansible_cli.cli import main; print('CLI 模块加载成功')"
```

## 10. 下一步

1. 查看 [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md) 了解详细用法
2. 创建自己的 inventory 文件
3. 编写和测试 playbook
4. 在真实环境中小规模试用
5. 将常用命令添加到脚本自动化

如果您遇到任何问题，请参考故障排除部分或在 GitHub 上创建 issue。