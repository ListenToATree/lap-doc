# 迁移路线图

## 总体策略

采用 4 阶段渐进式迁移，确保持续交付且不影响线上功能。

---

## Phase 0：基线建立（1-2 周）

### 任务清单

1. 冻结现有功能范围（以功能保留矩阵为准）
2. 建立功能保留矩阵 ✅（本文档已完成）
3. 建立性能基线（使用 `curl` + `time` 测量各端点 P50/P95）
4. 建立透明度基线（当前日志/指标/追踪覆盖率）
5. 搭建文档站、看板、CI 门禁
6. 运行 API 回归测试骨架，确认通过率

### 产出物

- [x] 功能保留矩阵 v1
- [x] API 追踪矩阵 v1
- [x] 回归测试骨架 v1
- [ ] 性能基线报告 v1
- [ ] 透明度基线报告 v1
- [ ] CI 门禁配置

### 里程碑门禁 M0

- 回归测试骨架可运行
- 文档站可部署

---

## Phase 1：兼容层与观测先行（2-3 周）

### 任务清单

1. **后端路由兼容层**
    - 添加 `/optimazation/*` → `/optimization/*` 路由别名
    - 确保 `ApiPrefixStripMiddleware` 正确处理
    - 修复 `middleware.py` 的 `from app.settings` → `from app.config` 导入

2. **后端认证强化**
    - 为所有非公开端点添加 `Depends(get_current_active_user)`
    - 公开端点白名单：`/`、`/user/login`、`/user/register`、`/meta/*`
    - JWT 密钥启动校验：非 debug 模式下密钥不能为默认值

3. **后端安全修复**
    - `attribute_name` 参数添加白名单校验
    - 内部异常不暴露给客户端
    - 移除硬编码数据库默认凭据

4. **OpenTelemetry 接入**
    - 安装 SDK + FastAPI/SQLAlchemy/Redis instrumentation
    - 配置 OTLP exporter
    - 日志注入 trace_id

5. **Prometheus 指标强化**
    - 添加缓存命中率、航线优化耗时指标

6. **API 契约快照**
    - 导出当前 OpenAPI schema 作为基线
    - 配置 CI 契约 diff 检查

### 产出物

- 兼容层上线（旧路径继续工作）
- 认证层上线
- 观测闭环建立（Tracing + Logging + Metrics）
- OpenAPI schema 基线

### 里程碑门禁 M1

- 功能零回归（pytest 全通过）
- 所有旧前端路径仍可访问
- 日志中可见 trace_id

---

## Phase 2：性能核心改造（3-5 周）

### 任务清单

1. **前端请求层重构**
    - 修复 Promise 反模式
    - 修复错误拦截器
    - 修复 DELETE 方法签名
    - 替换 `CancelToken` → `AbortController`
    - 设置合理超时（30s 普通 / 90s 航线优化）

2. **前端 Bundle 优化**
    - `moment.js` → `dayjs`
    - Element Plus Icons 按需导入
    - 路由懒加载
    - 移除 `createLogger()` 生产环境

3. **前端路由修复**
    - 子路由改为相对路径
    - `JSON.parse` 添加 try-catch
    - 添加 404 catch-all 路由

4. **后端缓存优化**
    - 上传后主动清除对应船舶缓存
    - 分层 TTL 策略
    - 添加缓存命中率监控

5. **后端查询优化**
    - `VesselStandardData` 添加复合索引
    - 修复 `VesselDataPerDay` 模型（date 类型、vessel_id PK）
    - 添加级联删除

6. **航线优化异步化**
    - `plan-all` 改为异步任务模式
    - Redis 存储任务状态和结果
    - 前端轮询任务状态

7. **压测集成**
    - Locust 压测脚本覆盖核心路径
    - CI 门禁：P95 不退化

### 产出物

- 性能优化版本
- 压测报告
- 前端重构版本

### 里程碑门禁 M2

- 关键接口 P95 达标（≤500ms）
- 首屏 LCP ≤2s
- Bundle ≤500KB gzip
- 压测通过

---

## Phase 3：收口与下线（2-3 周）

### 任务清单

1. **废弃代码清理**
    - 删除 `app/services/`、`app/routers/`、`app/models/`、`app/entities/`
    - 删除 `app/settings.py`、`app/db.py`
    - 删除 `app/core/cii_rating.py`、`clean.py`、`util.py`、`upload.py`
    - 删除 `Eapiservices.py`、`Emodels.py`、`Erouters.py`、`teee.py`

2. **前端清理**
    - 移除 `getCompanyShip()`（使用 `getVessel()` 替代）
    - 合并 `shipCii()` → `vesselCii()`
    - 移除或实现 `doEEOICompute`、`doDISTCompute`、`doTIMECompute`
    - 移除 `window._log`
    - 修复 `permission.js` document.title 逻辑

3. **兼容路由下线**
    - 监控 `/optimazation/*` 路径调用量
    - 调用量降至 0 后下线兼容路由
    - 前端统一使用 `/optimization/` 正确路径

4. **最终回归与验收**
    - 全量功能回归
    - 性能回归
    - 安全扫描

### 产出物

- 稳定版 release
- 迁移总结报告

### 里程碑门禁 M3

- 旧路径调用量 = 0
- 废弃代码已全部移除
- 全部回归测试通过

---

## 里程碑总览

```
Week 1-2     Week 3-5          Week 6-10           Week 11-13
┌─────────┐  ┌──────────────┐  ┌─────────────────┐  ┌─────────────┐
│ Phase 0 │→│   Phase 1    │→│    Phase 2      │→│  Phase 3   │
│ 基线建立 │  │ 兼容层+观测  │  │  性能核心改造   │  │ 收口与下线  │
│         │  │              │  │                 │  │             │
│ M0 门禁 │  │  M1 门禁     │  │   M2 门禁       │  │  M3 门禁    │
└─────────┘  └──────────────┘  └─────────────────┘  └─────────────┘
```
