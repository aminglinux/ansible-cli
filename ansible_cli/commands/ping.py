"""
Ping 测试命令
"""
import os
import click
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

from ..utils import run_ansible_command_sync

console = Console()


@click.command(name="ping")
@click.option(
    "--inventory", "-i",
    default="inventory.ini",
    help="Inventory 文件路径",
    type=click.Path(exists=True)
)
@click.option(
    "--host", "-H",
    help="指定单个主机（默认测试所有主机）"
)
@click.option(
    "--group", "-g",
    help="指定主机组"
)
@click.option(
    "--timeout", "-t",
    default=30,
    help="超时时间（秒）",
    type=int
)
@click.option(
    "--verbose", "-v",
    is_flag=True,
    help="显示详细信息"
)
def ping(inventory: str, host: str, group: str, timeout: int, verbose: bool):
    """
    Ping 测试主机连通性

    \b
    示例:
      ansible-cli ping
      ansible-cli ping --host web01
      ansible-cli ping --group webservers
      ansible-cli ping --timeout 10
    """
    if not os.path.exists(inventory):
        console.print(f"[red]错误: Inventory 文件不存在: {inventory}[/red]")
        return

    # 构建命令
    target = host if host else (group if group else "all")
    cmd = ["ansible", target, "-m", "ping", "-i", inventory]

    console.print(f"[bold cyan]正在测试主机连通性...[/bold cyan]")
    console.print(f"[dim]目标: {target}[/dim]")
    console.print(f"[dim]Inventory: {inventory}[/dim]")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
    ) as progress:
        progress.add_task(description="执行 Ping 测试...", total=None)
        result = run_ansible_command_sync(cmd, timeout=timeout)

    if result.get("timeout"):
        console.print(f"[red]错误: 测试超时（{timeout}秒）[/red]")
        return

    returncode = result.get("returncode", 1)
    stdout = result.get("stdout", "")
    stderr = result.get("stderr", "")

    if stderr and "WARNING" not in stderr:
        console.print(f"[yellow]警告:[/yellow] {stderr}")

    if verbose:
        if stdout:
            console.print(f"[bold cyan]详细输出:[/bold cyan]")
            console.print(stdout)
    else:
        # 解析结果
        successful_hosts = []
        failed_hosts = []

        lines = stdout.split('\n')
        for line in lines:
            line = line.strip()
            if line and "| SUCCESS" in line:
                host_name = line.split("|")[0].strip()
                successful_hosts.append(host_name)
            elif line and "| FAILED" in line or "| UNREACHABLE" in line:
                host_name = line.split("|")[0].strip()
                failed_hosts.append(host_name)

        # 显示结果
        if successful_hosts:
            console.print(f"[green]✓ 成功: {len(successful_hosts)} 台主机[/green]")
            if len(successful_hosts) <= 10:
                for host in successful_hosts:
                    console.print(f"  • {host}")
            else:
                console.print(f"  （显示前10台）")
                for host in successful_hosts[:10]:
                    console.print(f"  • {host}")
                if len(successful_hosts) > 10:
                    console.print(f"  ... 和其他 {len(successful_hosts) - 10} 台主机")

        if failed_hosts:
            console.print(f"[red]✗ 失败: {len(failed_hosts)} 台主机[/red]")
            for host in failed_hosts[:10]:
                console.print(f"  • {host}")
            if len(failed_hosts) > 10:
                console.print(f"  ... 和其他 {len(failed_hosts) - 10} 台主机")

        if not successful_hosts and not failed_hosts:
            console.print(f"[yellow]未找到明确的测试结果[/yellow]")
            if stdout:
                console.print(f"[dim]原始输出:[/dim]")
                console.print(stdout)

    if returncode == 0:
        console.print(f"[bold green]✓ Ping 测试完成，所有主机可达[/bold green]")
    else:
        console.print(f"[bold red]✗ Ping 测试失败，部分主机不可达[/bold red]")