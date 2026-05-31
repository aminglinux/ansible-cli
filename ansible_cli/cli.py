"""
Ansible CLI - 主命令行接口
"""
import sys
import os
import click
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from .commands import inventory, hosts, ping, adhoc, playbook, version

console = Console()


CONTEXT_SETTINGS = dict(
    help_option_names=["-h", "--help"],
    max_content_width=120,
)


@click.group(context_settings=CONTEXT_SETTINGS)
@click.option(
    "--inventory", "-i",
    default="inventory.ini",
    help="Inventory 文件路径",
    type=click.Path(),
    envvar="ANSIBLE_INVENTORY"
)
@click.option(
    "--verbose", "-v",
    is_flag=True,
    help="显示详细输出"
)
@click.option(
    "--debug", "-d",
    is_flag=True,
    help="调试模式"
)
@click.version_option(
    version="0.1.0",
    message="%(prog)s %(version)s"
)
@click.pass_context
def cli(ctx, inventory: str, verbose: bool, debug: bool):
    """
    🚀 Ansible CLI - 命令行工具用于管理 Ansible 操作

    \b
    一个基于原 MCP 服务器的命令行工具，可以直接通过命令行管理 Ansible 操作，
    无需通过 MCP 服务。

    \b
    主要功能:
      • inventory 管理 - 查看 inventory 主机组结构
      • 主机列表 - 列出所有主机
      • Ping 测试 - 测试主机连通性
      • Ad-hoc 命令 - 执行 ad-hoc Ansible 命令
      • Playbook 操作 - 验证、执行、生成 playbook
      • 版本信息 - 查看 Ansible 版本信息

    \b
    使用示例:
      ansible-cli inventory list
      ansible-cli ping
      ansible-cli ad-hoc "web01" "shell" "uptime"
      ansible-cli playbook run site.yml
      ansible-cli version

    更多帮助请使用: ansible-cli <command> --help
    """
    # 确保 context 对象存在
    ctx.ensure_object(dict)

    # 检查 Ansible 是否安装
    if debug:
        console.print(f"[dim]调试模式: Python {sys.version}[/dim]")
        console.print(f"[dim]工作目录: {os.getcwd()}[/dim]")

    # 检查 inventory 文件
    if inventory != "inventory.ini" and not os.path.exists(inventory):
        console.print(f"[yellow]警告: Inventory 文件不存在: {inventory}[/yellow]")
        console.print(f"[dim]将使用默认文件名 'inventory.ini'[/dim]")
        inventory = "inventory.ini"

    # 保存配置到 context
    ctx.obj["inventory"] = inventory
    ctx.obj["verbose"] = verbose
    ctx.obj["debug"] = debug


def check_ansible_installed():
    """检查 Ansible 是否安装"""
    try:
        import subprocess
        result = subprocess.run(
            ["ansible", "--version"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False
        )
        return result.returncode == 0
    except (subprocess.SubprocessError, FileNotFoundError):
        return False


def setup_commands(cli_instance):
    """设置所有命令"""
    # 添加命令组
    cli_instance.add_command(inventory.inventory)
    cli_instance.add_command(hosts.hosts)
    cli_instance.add_command(ping.ping)
    cli_instance.add_command(adhoc.adhoc)
    cli_instance.add_command(playbook.playbook)
    cli_instance.add_command(version.version)


def print_welcome():
    """打印欢迎信息"""
    welcome_text = Text()
    welcome_text.append("🚀 ", style="bold magenta")
    welcome_text.append("Ansible CLI", style="bold cyan")
    welcome_text.append(" - 命令行工具用于管理 Ansible 操作\n\n", style="dim")

    welcome_text.append("📋 ", style="bold yellow")
    welcome_text.append("主要功能:\n", style="bold")

    features = [
        ("• inventory 管理", "查看 inventory 主机组结构"),
        ("• 主机列表", "列出所有主机"),
        ("• Ping 测试", "测试主机连通性"),
        ("• Ad-hoc 命令", "执行 ad-hoc Ansible 命令"),
        ("• Playbook 操作", "验证、执行、生成 playbook"),
        ("• 版本信息", "查看 Ansible 版本信息")
    ]

    for title, desc in features:
        welcome_text.append(f"  {title}", style="cyan")
        welcome_text.append(f" - {desc}\n", style="dim")

    welcome_text.append(f"\n💡 ", style="bold green")
    welcome_text.append("使用 ", style="dim")
    welcome_text.append("ansible-cli <command> --help", style="bold white")
    welcome_text.append(" 查看具体命令帮助", style="dim")

    console.print(Panel(welcome_text, border_style="blue"))


def main():
    """主函数入口"""
    # 检查 Ansible 安装
    if not check_ansible_installed():
        console.print(Panel(
            "[red]错误: Ansible 未安装或不在 PATH 中[/red]\n\n"
            "[yellow]请先安装 Ansible:[/yellow]\n"
            "  Ubuntu/Debian: sudo apt install ansible\n"
            "  CentOS/RHEL: sudo yum install ansible\n"
            "  macOS: brew install ansible\n"
            "  pip: pip install ansible\n\n"
            "[dim]安装后请确保 'ansible' 命令可用[/dim]",
            title="依赖检查失败",
            border_style="red"
        ))
        sys.exit(1)

    # 设置命令
    setup_commands(cli)

    # 如果没有参数，显示欢迎信息和帮助
    if len(sys.argv) == 1:
        print_welcome()
        console.print("\n[bold]可用命令组:[/bold]")
        console.print("  inventory   - Inventory 管理")
        console.print("  hosts       - 主机管理")
        console.print("  ping        - Ping 测试")
        console.print("  ad-hoc      - 执行 ad-hoc 命令")
        console.print("  playbook    - Playbook 操作")
        console.print("  version     - 版本信息")
        console.print("\n[dim]使用 'ansible-cli <命令组> --help' 查看具体命令[/dim]")
        sys.exit(0)

    try:
        cli()
    except KeyboardInterrupt:
        console.print("\n[yellow]已取消操作[/yellow]")
        sys.exit(130)
    except Exception as e:
        if "--debug" in sys.argv or "-d" in sys.argv:
            raise
        console.print(f"[red]错误: {str(e)}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    main()