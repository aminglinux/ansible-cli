"""
版本信息命令
"""
import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from ..utils import run_ansible_command_sync

console = Console()


@click.command(name="version")
@click.option(
    "--verbose", "-v",
    is_flag=True,
    help="显示详细版本信息"
)
def version(verbose: bool):
    """
    显示 Ansible 版本信息

    \b
    示例:
      ansible-cli version
      ansible-cli version --verbose
    """
    # 获取 ansible 版本
    cmd = ["ansible", "--version"]
    result = run_ansible_command_sync(cmd)

    stdout = result.get("stdout", "")
    stderr = result.get("stderr", "")
    returncode = result.get("returncode", 1)

    if returncode != 0:
        console.print(f"[red]错误: 无法获取 Ansible 版本信息[/red]")
        if stderr:
            console.print(Panel(stderr, title="错误信息", border_style="red"))
        return

    if verbose:
        # 显示完整版本信息
        if stdout:
            lines = stdout.strip().split('\n')
            table = Table(title="Ansible 版本信息", show_header=False, box=None)
            table.add_column("项目", style="cyan", width=20)
            table.add_column("值", style="white")

            for i, line in enumerate(lines):
                if ":" in line:
                    key, value = line.split(":", 1)
                    table.add_row(key.strip(), value.strip())
                elif i == 0:  # 第一行通常是 "ansible [core X.X.X]" 格式
                    table.add_row("Ansible Core", line.strip())
                else:
                    table.add_row("", line.strip())

            console.print(table)

        # 检查其他相关工具
        console.print(f"[bold cyan]相关工具检查:[/bold cyan]")

        tools = [
            ("ansible-playbook", ["ansible-playbook", "--version"]),
            ("ansible-galaxy", ["ansible-galaxy", "--version"]),
            ("ansible-vault", ["ansible-vault", "--version"]),
            ("ansible-doc", ["ansible-doc", "--version"]),
        ]

        for tool_name, tool_cmd in tools:
            try:
                tool_result = run_ansible_command_sync(tool_cmd)
                if tool_result.get("returncode") == 0:
                    output = tool_result.get("stdout", "").split('\n')[0]
                    if output:
                        console.print(f"  [green]✓ {tool_name}:[/green] {output[:50]}...")
                    else:
                        console.print(f"  [green]✓ {tool_name}:[/green] 可用")
                else:
                    console.print(f"  [yellow]⚠ {tool_name}:[/yellow] 不可用")
            except Exception:
                console.print(f"  [red]✗ {tool_name}:[/red] 检查失败")

    else:
        # 简化显示
        if stdout:
            first_line = stdout.split('\n')[0]
            console.print(Panel(first_line, title="Ansible 版本", border_style="green"))
            console.print(f"[dim]使用 --verbose 选项查看详细信息[/dim]")

    # 显示 CLI 工具版本
    try:
        from .. import __version__ as cli_version
        console.print(f"[dim]Ansible CLI 版本: {cli_version}[/dim]")
    except ImportError:
        console.print(f"[dim]Ansible CLI: 开发版本[/dim]")