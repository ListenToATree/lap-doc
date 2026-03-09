# 透明度重构方案

## 1. 可观测性三支柱

### 1.1 Tracing — OpenTelemetry 全链路追踪

**当前状态**：仅有 `CorrelationIdMiddleware` 生成 8 字符 `X-ID` header，无全链路追踪。

**目标架构**：

```
前端 (Browser)         → X-Trace-Id header →
后端 (FastAPI)         → OpenTelemetry SDK →
  ├── HTTP span
  ├── DB span (SQLAlchemy instrumentation)
  ├── Redis span (redis instrumentation)
  └── External HTTP span (Open-Meteo)
Collector (OTLP)       → Jaeger / Tempo
```

**实施步骤**：

1. 后端安装 OpenTelemetry SDK：
```bash
uv add opentelemetry-api opentelemetry-sdk \
       opentelemetry-instrumentation-fastapi \
       opentelemetry-instrumentation-sqlalchemy \
       opentelemetry-instrumentation-redis \
       opentelemetry-instrumentation-requests \
       opentelemetry-exporter-otlp
```

2. 在 `main.py` lifespan 中初始化：
```python
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
FastAPIInstrumentor.instrument_app(app)
```

3. 保留 `X-ID` header 兼容，同时传播 W3C `traceparent` header
4. 前端 Axios 拦截器注入 `X-Trace-Id`（可选，用于关联前端操作）

### 1.2 Logging — 结构化 JSON 日志

**当前状态**：`core/logging.py` 已配置基础 logging，但无结构化输出，前端有 `console.log` 泄漏。

**目标格式**：

```json
{
  "timestamp": "2026-03-09T10:30:00Z",
  "level": "INFO",
  "logger": "app.modules.statistic.service",
  "message": "CII calculated",
  "trace_id": "abc12345",
  "user_id": 42,
  "vessel_id": 7,
  "latency_ms": 128,
  "endpoint": "/statistic/vessel/7/cii"
}
```

**实施**：

1. 使用 `python-json-logger` 或 `structlog`
2. 中间件自动注入 `trace_id`、`user_id`（从 JWT）
3. 前端移除所有 `console.log`（`fetch/index.js` 中 put/del 的 console.log）
4. Vite 构建配置 `drop: ['console']`（生产环境）

### 1.3 Metrics — Prometheus 指标强化

**当前状态**：`prometheus-fastapi-instrumentator` 已集成，提供基础请求计数和延迟。

**强化指标**：

| 指标名 | 类型 | 说明 |
|--------|------|------|
| `http_request_duration_seconds` | Histogram | 按 endpoint 分桶（已有） |
| `cache_hit_total` | Counter | 缓存命中次数 |
| `cache_miss_total` | Counter | 缓存未命中次数 |
| `upload_rows_processed` | Counter | 上传处理行数 |
| `route_optimization_duration_seconds` | Histogram | 航线优化计算耗时 |
| `db_query_duration_seconds` | Histogram | 数据库查询耗时 |
| `active_route_tasks` | Gauge | 进行中的航线计算任务数 |

```python
from prometheus_client import Counter, Histogram, Gauge

cache_hits = Counter('cache_hit_total', 'Total cache hits', ['endpoint'])
route_opt_duration = Histogram(
    'route_optimization_duration_seconds',
    'Time spent on route optimization',
    buckets=[1, 5, 10, 30, 60, 120]
)
```

## 2. 统一 Correlation ID 透传

**当前实现**（`core/middleware.py`）：

```python
app.add_middleware(
    CorrelationIdMiddleware,
    header_name="X-ID",
    transformer=lambda x: x[:8]
)
```

**问题**：

- 截断为 8 字符，碰撞概率高
- 不符合 W3C traceparent 标准
- 仅作用于 HTTP response header，未注入日志上下文

**优化方案**：

1. 保留 `X-ID` header 兼容旧客户端
2. 新增 `traceparent` / `tracestate` header（W3C 标准）
3. 使用 `contextvars` 将 trace_id 注入日志 formatter
4. OpenTelemetry SDK 自动处理传播

## 3. API 契约 diff 自动化

**目标**：每次 PR 自动检测 OpenAPI schema 变更，防止意外破坏公有 API。

**实施**：

```yaml
# .github/workflows/api-contract.yml
- name: Export OpenAPI schema
  run: |
    python -c "
    from app.main import create_app
    import json
    app = create_app()
    schema = app.openapi()
    with open('openapi.json', 'w') as f:
        json.dump(schema, f, indent=2)
    "

- name: Diff schema
  uses: oasdiff/oasdiff-action/breaking@main
  with:
    base: main:openapi.json
    revision: openapi.json
```

**变更分类**：

| 变更类型 | CI 行为 |
|----------|---------|
| 新增端点 | ✅ 通过 |
| 新增可选参数 | ✅ 通过 |
| 删除端点 | ❌ 阻断 |
| 修改参数类型 | ❌ 阻断 |
| 修改响应结构 | ⚠️ 警告 |

## 4. 错误分类与报告

**当前问题**：

- 上传接口直接暴露内部异常 `f"Internal server error: {str(e)}"`
- 错误码未标准化（有些返回 HTTP 500 + 业务 code 200）

**目标**：

```python
# 统一错误响应
{
  "code": "VESSEL_NOT_FOUND",       # 业务错误码
  "message": "船舶不存在",           # 用户可读消息
  "detail": null,                    # 仅 debug 模式返回堆栈
  "trace_id": "abc12345"            # 关联追踪
}
```

**实施**：

1. 在 `core/exceptions.py` 中定义标准错误码枚举
2. 全局异常处理器（已有 `setup_exception_handlers`）统一格式
3. 生产环境不返回 `detail`（堆栈信息）
4. 所有错误日志包含 `trace_id`
