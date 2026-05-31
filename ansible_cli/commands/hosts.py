"""
主机相关命令
"""
import os
import click
from rich.console import Console
from rich.table import Table

from ..utils import run_ansible_command_sync

console = Console()


@click.group(name="hosts")
def hosts():
    """主机管理命令"""
    pass


@hosts.command(name="list")
@click.option(
    "--inventory", "-i",
    default="inventory.ini",
    help="Inventory 文件路径",
    type=click.Path(exists=True)
)
@click.option(
    "--group", "-g",
    help="指定主机组（默认列出所有主机）"
)
@click.option(
    "--limit", "-l",
    help="限制显示的主机数量"
)
@click.option(
    "--verbose", "-v",
    is_flag=True,
    help="显示详细信息"
)
def list_hosts(inventory: str, group: str, limit: int, verbose: bool):
    """
    列出所有主机

    \b
    示例:
      ansible-cli hosts list
      ansible-cli hosts list --group webservers
      ansible-cli hosts list --inventory /path/to/inventory.ini
    """
    if not os.path.exists(inventory):
        console.print(f"[red]错误: Inventory 文件不存在: {inventory}[/red]")
        return

    # 构建命令
    target = group if group else "all"
    cmd = ["ansible", target, "-i", inventory, "--list-hosts"]

    result = run_ansible_command_sync(cmd)

    if result.get("returncode") != 0:
        console.print(f"[red]执行失败:[/red]")
        if result.get("stderr"):
            console.print(result["stderr"])
        return

    output = result["stdout"]
    stderr = result["stderr"]

    if stderr:
        console.print(f"[yellow]警告:[/yellow] {stderr}")

    if output:
        lines = output.strip().split('\n')
        # 过滤空行和注释
        host_lines = [line.strip() for line in lines if line.strip() and not line.startswith('#')]

        # 过滤掉 "hosts (N):" 标题行
        host_lines = [line for line in host_lines if not line.startswith('hosts')]

        # 应用限制
        if limit and limit > 0:
            host_lines = host_lines[:limit]

        if host_lines:
            if verbose:
                table = Table(title=f"主机列表 ({target})", show_header=True, header_style="bold cyan")
                table.add_column("序号", style="green")
                table.add_column("主机名", style="cyan")

                for i, host in enumerate(host_lines, 1):
                    table.add_row(str(i), host)

                console.print(table)
            else:
                console.print(f"[bold cyan]主机列表 ({target}):[/bold cyan]")
                for host in host_lines:
                    console.print(f"  • {host}")

            console.print(f"[green]共找到 {len(host_lines)} 台主机[/green]")
        else:
            console.print(f"[yellow]在主机组 '{target}' 中未找到主机[/yellow]")
    else:
        console.print(f"[yellow]未找到主机信息[/yellow]")