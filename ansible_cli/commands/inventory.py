"""
Inventory 相关命令
"""
import os
import json
import click
from typing import Optional
from rich.console import Console
from rich.table import Table
from rich.json import JSON

from ..utils import run_ansible_command_sync, parse_inventory_json, format_inventory_output

console = Console()


@click.group(name="inventory")
def inventory():
    """Inventory 管理命令"""
    pass


@inventory.command(name="list")
@click.option(
    "--inventory", "-i",
    default="inventory.ini",
    help="Inventory 文件路径",
    type=click.Path(exists=True)
)
@click.option(
    "--format", "-f",
    type=click.Choice(["json", "table", "simple"]),
    default="simple",
    help="输出格式"
)
@click.option(
    "--json-out", "-j",
    is_flag=True,
    help="以 JSON 格式输出（与 --format json 相同）"
)
def list_inventory(inventory: str, format: str, json_out: bool):
    """
    列出 inventory 主机组结构

    \b
    示例:
      ansible-cli inventory list
      ansible-cli inventory list --inventory /path/to/inventory.ini
      ansible-cli inventory list --format json
    """
    if not os.path.exists(inventory):
        console.print(f"[red]错误: Inventory 文件不存在: {inventory}[/red]")
        return

    cmd = ["ansible-inventory", "-i", inventory, "--list"]
    result = run_ansible_command_sync(cmd)

    if result.get("returncode") != 0:
        console.print(f"[red]执行失败:[/red]")
        if result.get("stderr"):
            console.print(result["stderr"])
        return

    output = result["stdout"]

    # 确定输出格式
    actual_format = "json" if json_out else format

    if actual_format == "json":
        console.print_json(output)
    elif actual_format == "simple":
        parsed_data = parse_inventory_json(output)
        if parsed_data:
            console.print(format_inventory_output(parsed_data))
        else:
            console.print(output)
    elif actual_format == "table":
        parsed_data = parse_inventory_json(output)
        if parsed_data:
            show_inventory_table(parsed_data)
        else:
            console.print(output)


def show_inventory_table(data: dict):
    """
    以表格形式显示 inventory
    """
    if not data:
        console.print("无 inventory 数据")
        return

    # 统计主机
    all_hosts = set()
    group_hosts = {}

    for group_name, group_info in data.items():
        if group_name == "_meta":
            continue

        hosts = group_info.get("hosts", [])
        if hosts:
            group_hosts[group_name] = hosts
            all_hosts.update(hosts)

    # 主机统计表
    table1 = Table(title="Inventory 概览", show_header=True, header_style="bold magenta")
    table1.add_column("项目", style="cyan")
    table1.add_column("数量", style="green")
    table1.add_row("总主机数", str(len(all_hosts)))
    table1.add_row("主机组数", str(len(group_hosts)))
    console.print(table1)

    # 主机组详情表
    if group_hosts:
        table2 = Table(title="主机组详情", show_header=True, header_style="bold yellow")
        table2.add_column("主机组", style="cyan")
        table2.add_column("主机数", style="green")
        table2.add_column("主机列表", style="white")

        for group_name, hosts in sorted(group_hosts.items()):
            table2.add_row(
                group_name,
                str(len(hosts)),
                ", ".join(sorted(hosts))
            )

        console.print(table2)