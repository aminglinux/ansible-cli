"""
Ad-hoc 命令
"""
import os
import click
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax

from ..utils import run_ansible_command_sync

console = Console()


@click.command(name="ad-hoc")
@click.argument("host", type=str)
@click.argument("module", type=str)
@click.argument("args", type=str)
@click.option(
    "--inventory", "-i",
    default="inventory.ini",
    help="Inventory 文件路径",
    type=click.Path(exists=True)
)
@click.option(
    "--become", "-b",
    is_flag=True,
    help="使用特权提升 (sudo)"
)
@click.option(
    "--become-user", "-u",
    default="root",
    help="特权提升的用户"
)
@click.option(
    "--verbose", "-v",
    is_flag=True,
    help="显示详细输出"
)
@click.option(
    "--timeout", "-t",
    default=60,
    help="超时时间（秒）",
    type=int
)
def adhoc(
    host: str,
    module: str,
    args: str,
    inventory: str,
    become: bool,
    become_user: str,
    verbose: bool,
    timeout: int
):
    """
    执行 Ansible ad-hoc 命令

    \b
    示例:
      ansible-cli ad-hoc "web01" "shell" "uptime"
      ansible-cli ad-hoc "all" "shell" "df -h"
      ansible-cli ad-hoc "webservers" "service" "name=nginx state=restarted" --become
      ansible-cli ad-hoc "db01" "copy" "src=/tmp/file.txt dest=/root/file.txt" -b -u root
    """
    if not os.path.exists(inventory):
        console.print(f"[red]错误: Inventory 文件不存在: {inventory}[/red]")
        return

    # 构建命令
    cmd = ["ansible", host, "-m", module, "-a", args, "-i", inventory]

    if become:
        cmd.append("--become")
        cmd.extend(["--become-user", become_user])

    console.print(f"[bold cyan]执行 Ad-hoc 命令:[/bold cyan]")
    console.print(f"[dim]主机: {host}[/dim]")
    console.print(f"[dim]模块: {module}[/dim]")
    console.print(f"[dim]参数: {args}[/dim]")
    if become:
        console.print(f"[dim]特权: 使用 {become_user} 用户[/dim]")

    result = run_ansible_command_sync(cmd, timeout=timeout)

    if result.get("timeout"):
        console.print(f"[red]错误: 命令执行超时（{timeout}秒）[/red]")
        return

    returncode = result.get("returncode", 1)
    stdout = result.get("stdout", "")
    stderr = result.get("stderr", "")

    # 显示错误
    if stderr and "WARNING" not in stderr:
        console.print(Panel(stderr, title="错误输出", border_style="red"))

    # 显示结果
    if stdout:
        if verbose:
            if module == "shell":
                # 对 shell 输出进行语法高亮
                syntax = Syntax(stdout, "bash", theme="monokai", line_numbers=True)
                console.print(Panel(syntax, title="命令输出", border_style="green"))
            else:
                # 其他模块输出
                console.print(Panel(stdout, title="输出结果", border_style="cyan"))
        else:
            # 简化输出
            lines = stdout.strip().split('\n')
            success_lines = [line for line in lines if "SUCCESS" in line]
            failed_lines = [line for line in lines if "FAILED" in line or "UNREACHABLE" in line]

            if success_lines:
                console.print(f"[green]✓ 成功执行[/green]")
                if len(success_lines) <= 5:
                    for line in success_lines:
                        host_info = line.split("|")[0].strip()
                        result_info = line.split("|")[1].strip()
                        console.print(f"  • {host_info}: {result_info[:50]}...")

            if failed_lines:
                console.print(f"[red]✗ 执行失败[/red]")
                for line in failed_lines[:3]:
                    console.print(f"  • {line}")
                if len(failed_lines) > 3:
                    console.print(f"  ... 和其他 {len(failed_lines) - 3} 个错误")

            if not success_lines and not failed_lines and stdout.strip():
                console.print(Panel(stdout.strip(), title="输出", border_style="yellow"))

    # 状态总结
    if returncode == 0:
        console.print(f"[bold green]✓ 命令执行成功[/bold green]")
    else:
        console.print(f"[bold red]✗ 命令执行失败 (返回码: {returncode})[/bold red]")