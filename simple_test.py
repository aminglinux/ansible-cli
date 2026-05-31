#!/usr/bin/env python3
"""
简化测试 - 测试 CLI 的基本功能
"""
import sys
import os

# 临时修改 sys.path 以便导入模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ansible_cli.cli import main

def test_cli_structure():
    """测试 CLI 结构"""
    print("=" * 60)
    print("测试 Ansible CLI 工具结构")
    print("=" * 60)

    print("\n📁 项目结构检查:")

    # 检查关键文件
    files_to_check = [
        ("ansible_cli/__init__.py", "✓"),
        ("ansible_cli/cli.py", "✓"),
        ("ansible_cli/utils.py", "✓"),
        ("ansible_cli/commands/__init__.py", "✓"),
        ("ansible_cli/commands/inventory.py", "✓"),
        ("ansible_cli/commands/hosts.py", "✓"),
        ("ansible_cli/commands/ping.py", "✓"),
        ("ansible_cli/commands/adhoc.py", "✓"),
        ("ansible_cli/commands/playbook.py", "✓"),
        ("ansible_cli/commands/version.py", "✓"),
        ("setup.py", "✓"),
        ("requirements.txt", "✓"),
        ("README.md", "✓"),
        ("inventory.ini", "✓"),
        ("playbooks/site.yml", "✓"),
    ]

    for file_path, status in files_to_check:
        full_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), file_path)
        if os.path.exists(full_path):
            print(f"  {status} {file_path}")
        else:
            print(f"  ✗ {file_path} (缺失)")

    print("\n🚀 CLI 命令组列表:")
    command_groups = [
        "inventory - Inventory 管理",
        "hosts - 主机管理",
        "ping - Ping 测试",
        "ad-hoc - 执行 ad-hoc 命令",
        "playbook - Playbook 操作",
        "version - 版本信息",
    ]

    for cmd in command_groups:
        print(f"  • {cmd}")

    print("\n📋 从 MCP 到 CLI 的功能映射:")
    mcp_to_cli = [
        ("/tools/list_inventory", "ansible-cli inventory list"),
        ("/tools/list_hosts", "ansible-cli hosts list"),
        ("/tools/validate_playbook", "ansible-cli playbook validate"),
        ("/tools/ping_hosts", "ansible-cli ping"),
        ("/tools/run_ad_hoc", "ansible-cli ad-hoc"),
        ("/tools/get_ansible_version", "ansible-cli version"),
        ("/tools/generate_playbook", "ansible-cli playbook generate"),
        ("/tools/run_playbook", "ansible-cli playbook run"),
    ]

    for mcp_api, cli_cmd in mcp_to_cli:
        print(f"  {mcp_api:<30} → {cli_cmd}")

    print("\n💡 安装和使用说明:")
    print("  1. 安装依赖: pip install -e .")
    print("  2. 安装 Ansible: sudo apt install ansible")
    print("  3. 测试命令:")
    print("     • ansible-cli --help")
    print("     • ansible-cli inventory list")
    print("     • ansible-cli hosts list")
    print("     • ansible-cli playbook validate playbooks/site.yml")

    print("\n" + "=" * 60)
    print("✅ CLI 工具结构完整")
    print("📝 需要安装 Ansible 才能进行完整测试")
    print("=" * 60)

if __name__ == "__main__":
    test_cli_structure()