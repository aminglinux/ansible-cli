"""
工具函数模块
"""
import asyncio
import json
import os
import subprocess
from typing import Dict, Any, List, Optional


def get_ansible_env() -> Dict[str, str]:
    """
    获取 Ansible 环境变量配置
    """
    env = os.environ.copy()
    env.setdefault("ANSIBLE_FORCE_COLOR", "0")
    env.setdefault("ANSIBLE_HOST_KEY_CHECKING", "False")
    return env


def run_ansible_command_sync(cmd: List[str], timeout: int = 60) -> Dict[str, Any]:
    """
    同步执行 Ansible 命令
    """
    try:
        result = subprocess.run(
            cmd,
            env=get_ansible_env(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            text=True,
        )

        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode,
        }
    except subprocess.TimeoutExpired:
        return {
            "stdout": "",
            "stderr": f"Command timed out after {timeout}s",
            "returncode": None,
            "timeout": True,
        }
    except Exception as e:
        return {
            "stdout": "",
            "stderr": f"Command execution failed: {str(e)}",
            "returncode": None,
            "error": str(e),
        }


async def run_ansible_command_async(cmd: List[str], timeout: int = 60) -> Dict[str, Any]:
    """
    异步执行 Ansible 命令
    """
    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env=get_ansible_env(),
        )

        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout)

        return {
            "stdout": stdout.decode() if stdout else "",
            "stderr": stderr.decode() if stderr else "",
            "returncode": proc.returncode,
        }
    except asyncio.TimeoutError:
        return {
            "stdout": "",
            "stderr": f"Command timed out after {timeout}s",
            "returncode": None,
            "timeout": True,
        }
    except Exception as e:
        return {
            "stdout": "",
            "stderr": f"Command execution failed: {str(e)}",
            "returncode": None,
            "error": str(e),
        }


def parse_inventory_json(output: str) -> Optional[Dict[str, Any]]:
    """
    解析 inventory JSON 输出
    """
    try:
        return json.loads(output)
    except json.JSONDecodeError:
        return None


def format_inventory_output(data: Dict[str, Any]) -> str:
    """
    格式化 inventory 输出
    """
    if not data:
        return "No inventory data available"

    # 简化显示
    lines = ["Inventory Structure:"]
    if "_meta" in data and "hostvars" in data["_meta"]:
        lines.append(f"  Hosts: {len(data['_meta']['hostvars'])}")

    for group_name, group_info in data.items():
        if group_name == "_meta":
            continue

        hosts = group_info.get("hosts", [])
        if hosts:
            lines.append(f"  [{group_name}]")
            for host in hosts:
                lines.append(f"    {host}")

    return "\n".join(lines)