#!/usr/bin/env python3
"""
测试 Ansible CLI 工具
"""
import subprocess
import sys
import os


def run_command(cmd, check=True):
    """运行命令并返回结果"""
    print(f"\n\033[1;36m▶ 运行命令: {cmd}\033[0m")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)

    if result.stdout:
        print(f"\033[1;32m输出:\033[0m")
        print(result.stdout)

    if result.stderr:
        print(f"\033[1;33m错误:\033[0m")
        print(result.stderr)

    if check and result.returncode != 0:
        print(f"\033[1;31m命令失败，返回码: {result.returncode}\033[0m")
        sys.exit(1)

    return result.returncode, result.stdout, result.stderr


def main():
    """主测试函数"""
    print("\033[1;35m" + "=" * 60 + "\033[0m")
    print("\033[1;35m🔧 测试 Ansible CLI 工具\033[0m")
    print("\033[1;35m" + "=" * 60 + "\033[0m")

    # 检查当前目录
    print(f"工作目录: {os.getcwd()}")

    # 测试 1: 显示帮助
    print("\n\033[1;34m测试 1: 显示帮助信息\033[0m")
    run_command("python -m ansible_cli.cli --help")

    # 测试 2: 显示版本
    print("\n\033[1;34m测试 2: 显示版本\033[0m")
    run_command("python -m ansible_cli.cli version")

    # 测试 3: 列出 inventory
    print("\n\033[1;34m测试 3: 列出 inventory\033[0m")
    run_command("python -m ansible_cli.cli inventory list")

    # 测试 4: 列出主机
    print("\n\033[1;34m测试 4: 列出主机\033[0m")
    run_command("python -m ansible_cli.cli hosts list")

    # 测试 5: 验证 playbook
    print("\n\033[1;34m测试 5: 验证 playbook\033[0m")
    run_command("python -m ansible_cli.cli playbook validate playbooks/site.yml")

    # 测试 6: 执行本地 ad-hoc 命令
    print("\n\033[1;34m测试 6: 执行本地 ad-hoc 命令\033[0m")
    run_command('python -m ansible_cli.cli ad-hoc "localhost" "shell" "echo Hello Ansible CLI" -i inventory.ini', check=False)

    print("\n\033[1;35m" + "=" * 60 + "\033[0m")
    print("\033[1;35m✅ 基本测试完成\033[0m")
    print("\033[1;35m" + "=" * 60 + "\033[0m")
    print("\n\033[1;32m更多测试命令:\033[0m")
    print("  # Ping 测试")
    print("  python -m ansible_cli.cli ping --host localhost")
    print("  \n  # 生成 playbook")
    print("  python -m ansible_cli.cli playbook generate test.yml")
    print("  \n  # 详细版本信息")
    print("  python -m ansible_cli.cli version --verbose")


if __name__ == "__main__":
    main()