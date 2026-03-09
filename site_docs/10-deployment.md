# 部署说明

## 1. Docker 部署

### 后端

```dockerfile
# backend/Dockerfile
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
COPY . /app
WORKDIR /app
RUN uv sync --frozen --no-cache
CMD ["/app/.venv/bin/fastapi", "run", "app/main.py", "--port", "8000", "--host", "0.0.0.0"]
```

**构建与运行**：

```bash
cd backend
docker build -t iasne-backend:latest .
docker run -d \
  --name iasne-backend \
  -p 18000:8000 \
  --env-file .env \
  iasne-backend:latest
```

### 前端

```bash
cd IASNE
npm install
npm run build
# 产物在 dist/，部署到 Nginx
```

### docker-compose 示例

```yaml
version: '3.8'
services:
  backend:
    build: ./backend
    ports:
      - "18000:8000"
    env_file: ./backend/.env
    depends_on:
      - mysql
      - redis

  frontend:
    image: nginx:alpine
    ports:
      - "8001:80"
    volumes:
      - ./IASNE/dist:/usr/share/nginx/html
      - ./IASNE/nginx.conf:/etc/nginx/conf.d/default.conf

  mysql:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: ${DB_PASSWORD}
      MYSQL_DATABASE: iasne
    volumes:
      - mysql_data:/var/lib/mysql

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  mysql_data:
```

## 2. 环境变量清单

### 后端（`backend/.env`）

| 变量名 | 默认值 | 说明 | 必须 |
|--------|--------|------|------|
| `DEBUG` | `false` | 调试模式 | 否 |
| `ENVIRONMENT` | `production` | 环境标识 | 否 |
| `DATABASE_URL` | `mysql+pymysql://root:123456@localhost/db` | MySQL 连接串 | ✅ 是 |
| `REDIS_URL` | `redis://localhost` | Redis 连接串 | 否（降级为内存缓存） |
| `CACHE_TTL` | `3600` | 默认缓存 TTL（秒） | 否 |
| `CORS_ORIGINS` | `http://localhost,http://localhost:8000` | CORS 白名单（逗号分隔） | ✅ 是 |
| `JWT_SECRET_KEY` | `change-me-in-production` | JWT 签名密钥 | ✅ 是（生产必改） |
| `JWT_ALGORITHM` | `HS256` | JWT 算法 | 否 |
| `JWT_EXPIRE_MINUTES` | `30` | Token 过期时间 | 否 |
| `UPLOAD_TIMEOUT` | `1800` | 上传超时（秒） | 否 |
| `MAX_FILE_SIZE` | `104857600` | 最大上传文件（100MB） | 否 |
| `LOG_LEVEL` | `INFO` | 日志级别 | 否 |
| `LOG_FILE` | `app.log` | 日志文件路径 | 否 |

### 前端环境

| 变量/配置 | 位置 | 说明 |
|-----------|------|------|
| API 代理目标 | `vite.config.js` → proxy | 默认 `http://127.0.0.1:18000` |
| 生产 API 地址 | `src/build/config.js` | 当前硬编码 `http://101.34.76.253` |

!!! warning "安全提醒"
    - 生产环境 **必须** 修改 `JWT_SECRET_KEY`
    - 生产环境 **必须** 修改 `DATABASE_URL` 凭据
    - 生产环境 **应该** 使用 HTTPS

## 3. CI/CD 流水线

### 文档站部署

```yaml
# .github/workflows/deploy.yml
# 触发：push to main / workflow_dispatch
# 构建 MkDocs → 部署到 GitHub Pages
```

### API 回归测试

```yaml
# .github/workflows/api-regression.yml
# 触发：workflow_dispatch（手动）
# 模式 1：指向远程 API_BASE_URL
# 模式 2：本地启动后端
```

### 推荐 CI 流水线（完整版）

```
Push/PR to main
  ├── Backend Tests
  │     ├── pip install / uv sync
  │     ├── pytest unit tests
  │     ├── OpenAPI schema diff
  │     └── Security audit (uv audit)
  │
  ├── Frontend Build
  │     ├── npm install
  │     ├── npm run lint
  │     ├── npm run build
  │     └── Bundle size check
  │
  ├── API Regression (on staging)
  │     ├── Deploy to staging
  │     ├── pytest API tests
  │     └── Performance baseline check
  │
  └── Docs Deploy
        ├── mkdocs build
        └── Deploy to GitHub Pages
```

## 4. 端口映射参考

| 服务 | 开发端口 | Docker 端口 | 说明 |
|------|----------|-------------|------|
| 后端 FastAPI | 18000 | 8000 → 18000 | 主 API 服务 |
| 前端 Vite Dev | 8001 | - | 仅开发环境 |
| 前端 Nginx | - | 80 → 8001 | 生产构建产物 |
| MySQL | 3306 | 3306 | 数据库 |
| Redis | 6379 | 6379 | 缓存 |
| Prometheus | 9090 | 9090 | 指标收集 |
| Jaeger | 16686 | 16686 | 追踪 UI |
