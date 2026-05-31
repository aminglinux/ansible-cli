# Ansible CLI 使用示例

以下是在安装 Ansible 后可以使用的 CLI 命令示例：

## 1. 基础命令

### 显示帮助
```bash
ansible-cli --help
ansible-cli inventory --help
ansible-cli playbook --help
```

### 显示版本
```bash
ansible-cli version
ansible-cli version --verbose
```

## 2. Inventory 管理

### 列出 inventory 结构
```bash
# 使用默认 inventory.ini
ansible-cli inventory list

# 使用 JSON 格式输出
ansible-cli inventory list --format json

# 指定 inventory 文件
ansible-cli inventory list --inventory /path/to/production.ini

# 表格格式输出
ansible-cli inventory list --format table
```

## 3. 主机管理

### 列出所有主机
```bash
ansible-cli hosts list

# 列出特定主机组
ansible-cli hosts list --group webservers

# 限制显示数量
ansible-cli hosts list --limit 5

# 显示详细信息
ansible-cli hosts list --verbose
```

## 4. Ping 测试

### 测试所有主机
```bash
ansible-cli ping

# 测试单个主机
ansible-cli ping --host web01

# 测试主机组
ansible-cli ping --group webservers

# 设置超时时间
ansible-cli ping --timeout 10

# 显示详细信息
ansible-cli ping --verbose
```

## 5. Ad-hoc 命令

### 基本 ad-hoc 命令
```bash
# 在单个主机上执行命令
ansible-cli ad-hoc "web01" "shell" "uptime"

# 在所有主机上执行命令
ansible-cli ad-hoc "all" "shell" "df -h"

# 在主机组上执行命令
ansible-cli ad-hoc "webservers" "shell" "free -m"
```

### 使用特权
```bash
# 使用 sudo
ansible-cli ad-hoc "db01" "apt" "name=nginx state=latest" --become

# 指定特权用户
ansible-cli ad-hoc "app01" "copy" "src=/tmp/file.txt dest=/root/file.txt" -b -u root
```

### 常用模块示例
```bash
# 文件模块
ansible-cli ad-hoc "web01" "file" "path=/tmp/test state=directory"

# 服务模块
ansible-cli ad-hoc "web01" "service" "name=nginx state=restarted" --become

# 用户模块
ansible-cli ad-hoc "db01" "user" "name=testuser state=present" --become

# 复制模块
ansible-cli ad-hoc "app01" "copy" "content='Hello World' dest=/tmp/hello.txt"
```

## 6. Playbook 操作

### 验证 playbook 语法
```bash
# 基本验证
ansible-cli playbook validate site.yml

# 显示 playbook 内容
ansible-cli playbook validate site.yml --show-playbook

# 指定 inventory
ansible-cli playbook validate deploy.yml --inventory production.ini
```

### 执行 playbook
```bash
# 基本执行
ansible-cli playbook run site.yml

# 检查模式（不实际执行）
ansible-cli playbook run site.yml --check

# 传递额外变量
ansible-cli playbook run deploy.yml -e version=1.0 -e env=production

# 执行特定标签
ansible-cli playbook run app.yml --tags deploy,restart

# 跳过特定标签
ansible-cli playbook run app.yml --skip-tags test

# 限制执行主机
ansible-cli playbook run site.yml --limit webservers

# 显示差异
ansible-cli playbook run site.yml --diff

# 详细输出
ansible-cli playbook run site.yml --verbose

# 自动确认执行
ansible-cli playbook run site.yml --yes
```

### 生成 playbook
```bash
# 基本生成
ansible-cli playbook generate install_nginx.yml

# 指定参数生成
ansible-cli playbook generate setup_app.yml \
  --title "部署应用" \
  --hosts webservers \
  --task-name "安装依赖" \
  --module apt \
  --args "name=nginx state=latest"

# 交互式编辑
ansible-cli playbook generate custom.yml  # 会提示编辑内容

# 指定输出目录
ansible-cli playbook generate deployment.yml --output-dir ./deployments
```

## 7. 全局选项

### 指定 inventory 文件
```bash
# 作为全局选项
ansible-cli --inventory production.ini inventory list
ansible-cli --inventory production.ini ping
ansible-cli --inventory production.ini playbook run site.yml

# 通过环境变量
export ANSIBLE_INVENTORY=/path/to/production.ini
ansible-cli inventory list
```

### 调试模式
```bash
ansible-cli --debug inventory list
```

### 详细输出
```bash
ansible-cli --verbose inventory list
```

## 8. 实际工作流示例

### 示例 1: 基础系统检查
```bash
# 1. 检查 inventory
ansible-cli inventory list

# 2. 列出所有主机
ansible-cli hosts list

# 3. Ping 测试
ansible-cli ping

# 4. 检查磁盘空间
ansible-cli ad-hoc "all" "shell" "df -h"

# 5. 检查内存使用
ansible-cli ad-hoc "all" "shell" "free -m"

# 6. 检查系统负载
ansible-cli ad-hoc "all" "shell" "uptime"
```

### 示例 2: 应用部署前检查
```bash
# 1. 验证部署 playbook
ansible-cli playbook validate deploy.yml

# 2. 检查目标主机状态
ansible-cli ping --group appservers

# 3. 检查服务状态
ansible-cli ad-hoc "appservers" "service" "name=app status" --become

# 4. 检查磁盘空间
ansible-cli ad-hoc "appservers" "shell" "df -h /opt/app"

# 5. 执行部署（检查模式）
ansible-cli playbook run deploy.yml --check -e version=2.0

# 6. 实际部署
ansible-cli playbook run deploy.yml -e version=2.0 --yes
```

### 示例 3: 日常运维
```bash
# 1. 生成日志收集 playbook
ansible-cli playbook generate collect_logs.yml \
  --title "收集系统日志" \
  --hosts all \
  --task-name "收集系统日志" \
  --module shell \
  --args "journalctl --since '1 hour ago' > /tmp/system-logs.txt"

# 2. 执行日志收集
ansible-cli playbook run collect_logs.yml

# 3. 收集日志文件
ansible-cli ad-hoc "all" "fetch" "src=/tmp/system-logs.txt dest=/logs/ flat=yes"

# 4. 清理临时文件
ansible-cli ad-hoc "all" "file" "path=/tmp/system-logs.txt state=absent"
```

## 9. 使用技巧

### 结合 shell 脚本
```bash
#!/bin/bash
# 批量执行多个命令

TARGET_HOSTS="webservers"

echo "=== 开始系统检查 ==="
ansible-cli ping --group "$TARGET_HOSTS"

echo "=== 检查系统资源 ==="
ansible-cli ad-hoc "$TARGET_HOSTS" "shell" "df -h"
ansible-cli ad-hoc "$TARGET_HOSTS" "shell" "free -m"
ansible-cli ad-hoc "$TARGET_HOSTS" "shell" "uptime"

echo "=== 检查服务状态 ==="
ansible-cli ad-hoc "$TARGET_HOSTS" "service" "name=nginx status" --become

echo "=== 完成 ==="
```

### 使用环境变量配置
```bash
# 在 .bashrc 或 .zshrc 中添加
export ANSIBLE_INVENTORY="$HOME/ansible/inventory"
export ANSIBLE_CONFIG="$HOME/ansible/ansible.cfg"

# 设置别名
alias acli="ansible-cli"
alias ainv="ansible-cli inventory list"
alias aping="ansible-cli ping"
alias aexec="ansible-cli ad-hoc"
alias aplay="ansible-cli playbook run"
```

### 结合其他工具
```bash
# 使用 jq 处理 JSON 输出
ansible-cli inventory list --format json | jq '.["_meta"].hostvars'

# 使用 grep 过滤输出
ansible-cli hosts list --verbose | grep -E "(webserver|dbserver)"

# 保存输出到文件
ansible-cli inventory list > inventory-report.txt
ansible-cli playbook validate site.yml 2>&1 | tee validation.log

# 定时任务
0 9 * * * /usr/local/bin/ansible-cli ping --group production >> /var/log/ansible/ping.log
```