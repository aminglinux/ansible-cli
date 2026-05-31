"""
Playbook 相关命令
"""
import os
import json
import click
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.syntax import Syntax
from rich.prompt import Prompt, Confirm

from ..utils import run_ansible_command_sync

console = Console()


@click.group(name="playbook")
def playbook():
    """Playbook 管理命令"""
    pass


@playbook.command(name="validate")
@click.argument("playbook_file", type=click.Path(exists=True))
@click.option(
    "--inventory", "-i",
    default="inventory.ini",
    help="Inventory 文件路径",
    type=click.Path(exists=True)
)
@click.option(
    "--show-playbook", "-s",
    is_flag=True,
    help="显示 playbook 内容"
)
def validate(playbook_file: str, inventory: str, show_playbook: bool):
    """
    验证 playbook 语法

    \b
    示例:
      ansible-cli playbook validate site.yml
      ansible-cli playbook validate deploy.yml -i production.ini
    """
    if not os.path.exists(inventory):
        console.print(f"[red]错误: Inventory 文件不存在: {inventory}[/red]")
        return

    console.print(f"[bold cyan]验证 playbook: {playbook_file}[/bold cyan]")

    if show_playbook:
        try:
            with open(playbook_file, 'r', encoding='utf-8') as f:
                content = f.read()
            syntax = Syntax(content, "yaml", theme="monokai", line_numbers=True)
            console.print(Panel(syntax, title=f"Playbook 内容: {playbook_file}", border_style="blue"))
        except Exception as e:
            console.print(f"[yellow]无法读取 playbook: {str(e)}[/yellow]")

    cmd = ["ansible-playbook", playbook_file, "--syntax-check", "-i", inventory]

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
    ) as progress:
        progress.add_task(description="正在验证语法...", total=None)
        result = run_ansible_command_sync(cmd)

    stdout = result.get("stdout", "")
    stderr = result.get("stderr", "")

    if result.get("returncode") == 0:
        console.print(f"[bold green]✓ Playbook 语法检查通过[/bold green]")
        if stdout:
            console.print(f"[dim]{stdout}[/dim]")
    else:
        console.print(f"[bold red]✗ Playbook 语法检查失败[/bold red]")
        if stdout:
            console.print(f"[white]{stdout}[/white]")
        if stderr:
            console.print(Panel(stderr, title="错误信息", border_style="red"))


@playbook.command(name="run")
@click.argument("playbook_file", type=click.Path(exists=True))
@click.option(
    "--inventory", "-i",
    default="inventory.ini",
    help="Inventory 文件路径",
    type=click.Path(exists=True)
)
@click.option(
    "--extra-vars", "-e",
    multiple=True,
    help="额外变量，如 key=value"
)
@click.option(
    "--tags", "-t",
    help="仅执行指定标签的任务"
)
@click.option(
    "--skip-tags", "-T",
    help="跳过指定标签的任务"
)
@click.option(
    "--limit", "-l",
    help="限制执行的主机"
)
@click.option(
    "--check", "-C",
    is_flag=True,
    help="检查模式（不实际执行）"
)
@click.option(
    "--diff", "-D",
    is_flag=True,
    help="显示文件差异"
)
@click.option(
    "--verbose", "-v",
    is_flag=True,
    help="显示详细输出"
)
@click.option(
    "--yes", "-y",
    is_flag=True,
    help="自动确认执行"
)
def run(
    playbook_file: str,
    inventory: str,
    extra_vars: tuple,
    tags: str,
    skip_tags: str,
    limit: str,
    check: bool,
    diff: bool,
    verbose: bool,
    yes: bool
):
    """
    执行 playbook

    \b
    示例:
      ansible-cli playbook run site.yml
      ansible-cli playbook run deploy.yml -i production.ini
      ansible-cli playbook run app.yml -e version=1.0 -e env=prod
      ansible-cli playbook run update.yml --check
    """
    if not os.path.exists(inventory):
        console.print(f"[red]错误: Inventory 文件不存在: {inventory}[/red]")
        return

    if not yes:
        console.print(f"[bold yellow]即将执行 playbook:[/bold yellow]")
        console.print(f"  Playbook: {playbook_file}")
        console.print(f"  Inventory: {inventory}")
        if extra_vars:
            console.print(f"  额外变量: {list(extra_vars)}")
        if tags:
            console.print(f"  仅执行标签: {tags}")
        if check:
            console.print(f"  模式: [cyan]检查模式（不会实际执行）[/cyan]")

        if not Confirm.ask("确认执行?"):
            console.print("[yellow]已取消执行[/yellow]")
            return

    # 构建命令
    cmd = ["ansible-playbook", playbook_file, "-i", inventory]

    # 添加参数
    if extra_vars:
        for var in extra_vars:
            cmd.extend(["--extra-vars", var])

    if tags:
        cmd.extend(["--tags", tags])

    if skip_tags:
        cmd.extend(["--skip-tags", skip_tags])

    if limit:
        cmd.extend(["--limit", limit])

    if check:
        cmd.append("--check")

    if diff:
        cmd.append("--diff")

    if verbose:
        cmd.append("-vvv")

    console.print(f"[bold cyan]开始执行 playbook...[/bold cyan]")

    # 执行命令
    result = run_ansible_command_sync(cmd, timeout=300)  # 5分钟超时

    stdout = result.get("stdout", "")
    stderr = result.get("stderr", "")
    returncode = result.get("returncode", 1)

    # 显示结果
    if stderr and "WARNING" not in stderr:
        console.print(Panel(stderr, title="错误输出", border_style="red"))

    if stdout:
        if verbose:
            console.print(Panel(stdout, title="执行输出", border_style="cyan"))
        else:
            # 简化输出
            lines = stdout.split('\n')
            task_lines = [line for line in lines if "TASK [" in line]
            failed_lines = [line for line in lines if "FAILED!" in line]

            if task_lines:
                console.print("[bold cyan]任务执行摘要:[/bold cyan]")
                for task in task_lines[-10:]:  # 显示最后10个任务
                    if "PLAY RECAP" not in task:
                        console.print(f"  {task}")

            if failed_lines:
                console.print(f"[bold red]失败任务:[/bold red]")
                for failed in failed_lines:
                    console.print(f"  {failed}")

    if returncode == 0:
        console.print(f"[bold green]✓ Playbook 执行成功[/bold green]")
    else:
        console.print(f"[bold red]✗ Playbook 执行失败 (返回码: {returncode})[/bold red]")


@playbook.command(name="generate")
@click.argument("filename", type=str)
@click.option(
    "--title", "-t",
    default="示例 Playbook",
    help="Playbook 标题"
)
@click.option(
    "--hosts", "-H",
    default="all",
    help="目标主机"
)
@click.option(
    "--task-name", "-n",
    default="示例任务",
    help="任务名称"
)
@click.option(
    "--module", "-m",
    default="debug",
    help="模块名称"
)
@click.option(
    "--args", "-a",
    default="msg='Hello Ansible'",
    help="模块参数"
)
@click.option(
    "--output-dir", "-o",
    default="./playbooks",
    help="输出目录"
)
def generate(
    filename: str,
    title: str,
    hosts: str,
    task_name: str,
    module: str,
    args: str,
    output_dir: str
):
    """
    生成 playbook 文件

    \b
    示例:
      ansible-cli playbook generate deploy_app.yml
      ansible-cli playbook generate setup.yml --hosts webservers --module shell --args "apt update"
      ansible-cli playbook generate custom.yml --interactive
    """
    # 确保文件扩展名
    if not filename.endswith(('.yml', '.yaml')):
        filename += '.yml'

    # 构建 playbook 内容
    playbook_content = f"""---
# {title}
# 生成时间: {click.get_current_context().find_root().info_name}

- name: {title}
  hosts: {hosts}
  gather_facts: false
  tasks:
    - name: {task_name}
      {module}:
        {args}
"""

    # 交互式编辑
    console.print(f"[bold cyan]Playbook 预览:[/bold cyan]")
    syntax = Syntax(playbook_content, "yaml", theme="monokai", line_numbers=True)
    console.print(Panel(syntax, title=f"生成的 Playbook: {filename}", border_style="blue"))

    if Confirm.ask("是否编辑内容?"):
        editor = os.environ.get('EDITOR', 'vim')
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yml', delete=False) as tmp:
            tmp.write(playbook_content)
            tmp_path = tmp.name

        try:
            import subprocess
            subprocess.run([editor, tmp_path])
            with open(tmp_path, 'r', encoding='utf-8') as f:
                playbook_content = f.read()
        finally:
            os.unlink(tmp_path)

    # 确认保存
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, filename)

    if os.path.exists(output_path):
        if not Confirm.ask(f"文件 {output_path} 已存在，是否覆盖?"):
            console.print("[yellow]已取消保存[/yellow]")
            return

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(playbook_content)

    console.print(f"[bold green]✓ Playbook 已保存到: {output_path}[/bold green]")
    console.print(f"[dim]文件大小: {len(playbook_content)} 字节[/dim]")