# Docker Compose Helper CN

一个中文 Docker Compose 小助手，用来检查 compose 文件、列出服务、端口、镜像和 volume，适合部署 sub2api、n8n、Postgres、Redis 等自托管项目时快速排查。

## 关键词

`Docker Compose`、`自托管部署`、`sub2api`、`PostgreSQL`、`Redis`、`运维脚本`

## 功能

- 读取 `docker-compose.yml`
- 列出服务、镜像、端口、volume
- 检查常见风险：未设置 restart、端口暴露、缺少 healthcheck
- 输出中文报告

## 依赖

默认无第三方依赖。安装 `pyyaml` 后解析会更完整：

```bash
python3 -m pip install pyyaml
```

## 使用

```bash
python3 compose_helper.py docker-compose.yml
```

## 许可

MIT
