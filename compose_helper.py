#!/usr/bin/env python3
"""Docker Compose inspection helper."""

from __future__ import annotations

import argparse
from pathlib import Path

try:
    import yaml
except ModuleNotFoundError:
    yaml = None


def as_list(value):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def inspect_compose(path: Path) -> None:
    data = load_compose(path)
    services = data.get("services", {})
    print("Docker Compose Helper CN")
    print()
    print(f"文件: {path}")
    print(f"服务数量: {len(services)}")
    print()

    for name, service in services.items():
        print(f"服务: {name}")
        print(f"- 镜像: {service.get('image') or '本地构建'}")
        print(f"- 重启策略: {service.get('restart') or '未设置'}")
        ports = as_list(service.get("ports"))
        print(f"- 端口: {', '.join(map(str, ports)) if ports else '无'}")
        volumes = as_list(service.get("volumes"))
        print(f"- 挂载: {len(volumes)} 个")
        health = "有" if service.get("healthcheck") else "无"
        print(f"- 健康检查: {health}")
        warnings = []
        if not service.get("restart"):
            warnings.append("建议设置 restart: unless-stopped")
        if ports and any(str(item).startswith("0.0.0.0:") for item in ports):
            warnings.append("端口暴露到 0.0.0.0，确认是否需要公网访问")
        if not service.get("healthcheck"):
            warnings.append("生产环境建议补充 healthcheck")
        if warnings:
            print("- 提醒:")
            for warning in warnings:
                print(f"  - {warning}")
        print()


def load_compose(path: Path) -> dict:
    text = path.read_text()
    if yaml is not None:
        return yaml.safe_load(text) or {}
    return load_compose_light(text)


def load_compose_light(text: str) -> dict:
    """A small fallback parser for common Compose service metadata."""
    services: dict[str, dict] = {}
    in_services = False
    current: str | None = None
    current_list_key: str | None = None

    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        line = raw.strip()
        if indent == 0 and line == "services:":
            in_services = True
            continue
        if indent == 0 and line.endswith(":") and line != "services:":
            in_services = False
        if not in_services:
            continue
        if indent == 2 and line.endswith(":"):
            current = line[:-1]
            services[current] = {}
            current_list_key = None
            continue
        if current is None or indent < 4:
            continue
        if indent == 4 and ":" in line:
            key, value = [part.strip() for part in line.split(":", 1)]
            current_list_key = None
            if value:
                services[current][key] = value.strip('"')
            else:
                services[current][key] = []
                current_list_key = key
            continue
        if indent >= 6 and line.startswith("- ") and current_list_key:
            services[current].setdefault(current_list_key, []).append(line[2:].strip('"'))

    return {"services": services}


def main() -> int:
    parser = argparse.ArgumentParser(description="Docker Compose 中文检查工具")
    parser.add_argument("file", type=Path, help="docker-compose.yml 路径")
    args = parser.parse_args()
    inspect_compose(args.file)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
