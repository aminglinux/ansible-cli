#!/usr/bin/env python3
"""
Ansible CLI - 命令行工具用于管理 Ansible 操作
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="ansible-cli",
    version="0.1.0",
    author="aminglinux",
    author_email="",
    description="命令行工具用于管理 Ansible 操作",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/aminglinux/ansible-cli",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.7",
    install_requires=[
        "click>=8.0.0",
        "rich>=10.0.0",
    ],
    entry_points={
        "console_scripts": [
            "ansible-cli=ansible_cli.cli:main",
        ],
    },
)