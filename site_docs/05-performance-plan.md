# 性能重构方案

## 一、前端性能优化

### 1.1 请求层重构

**现状问题**：

- `fetch/index.js` 使用 Promise 反模式（`new Promise(resolve => ...)` 包裹已有 Promise），错误永不 reject
- `fetch/http.js` 错误拦截器吞掉异常，返回 `undefined` 给调用方
- 共享 `CancelToken` 导致取消一个请求时取消所有请求
- HTTP DELETE 方法签名错误（`data` 传入 `config` 位置）
- 60 分钟超时设置过长

**优化方案**：

```javascript
// 1. 移除 Promise 反模式，直接返回 axios promise
async get(path, params) {
  return httpClient.get(path, { params });
}

// 2. 修复错误拦截器，正确 reject
responseInterceptor.onRejected = (error) => {
  ElMessage.error(error.response?.data?.message || '网络错误');
  return Promise.reject(error);  // 不再吞错误
};

// 3. 改用 AbortController 替代共享 CancelToken
const controller = new AbortController();
httpClient.get(path, { signal: controller.signal });

// 4. 修复 DELETE 签名
async del(path, data) {
  return httpClient.delete(path, { data });
}

// 5. 合理超时设置
timeout: 30_000,  // 30s 普通请求
// 航线优化单独设置 90s
```

### 1.2 Bundle 体积优化

| 优化项 | 预估收益 |
|--------|----------|
| `moment.js` → `dayjs` | -298KB |
| Element Plus Icons 按需导入 | -150KB+ |
| Vuex `createLogger()` 仅 dev 环境启用 | 微量 |
| 路由懒加载（`() => import()`） | 首屏减少 60%+ |
| 移除 `clean-webpack-plugin`、`typescript` 等无用 devDeps | 构建速度提升 |
| 移除 `terser` 从 dependencies 到 devDependencies | 语义正确 |

**路由懒加载示例**：

```javascript
// 当前：同步导入所有视图
import Home from '@/views/Home/index.vue'

// 优化：异步按需加载
const Home = () => import('@/views/Home/index.vue')
```

### 1.3 图表渲染优化

- ECharts `BaseChart.vue` 组件增加 `resize` 防抖（当前无）
- 数据量 >1000 点时启用 `dataZoom` + `sampling`
- 散点图/直方图考虑 `large: true` 模式
- Analysis 页面 3 个图表并行请求，不串行等待

### 1.4 请求合并与缓存

- 首页进入时 `getCompany()` + `getVessel()` + `getCompanyShip()` 有重复请求（`getCompanyShip` 实际调用与 `getVessel` 相同端点），合并为一次调用
- 元数据请求（`fuel_type`、`ship_type`、`attributes`）结果存入 Vuex，避免重复请求
- 使用请求去重（相同 URL + params 在进行中时复用 Promise）

---

## 二、后端性能优化

### 2.1 查询优化

**当前问题**：

- `statistic` 模块的 `attribute-frequencies`、`attribute-values` 每次全表扫描 `VesselStandardData`
- `attribute_name` 通过 `getattr()` 动态访问列，无法利用索引

**优化方案**：

1. 为 `VesselStandardData` 高频查询列添加索引：`vessel_id + date` 复合索引
2. `attribute_name` 限制为白名单，配合预计算物化视图
3. CII 统计查询增加 `vessel_id` 和日期范围筛选，避免全表扫描
4. 油耗统计考虑使用 `GROUP BY` 下推到 MySQL 引擎

### 2.2 缓存策略升级

```python
# 当前：固定 TTL，无失效机制
@cache(expire=86400)  # 24h
async def get_vessel_cii(vessel_id: int, ...): ...

# 优化：上传后主动失效
async def upload_standard_data(vessel_id: int, ...):
    # ... 上传处理 ...
    await FastAPICache.clear(namespace=f"vessel:{vessel_id}")  # 清除该船舶所有缓存

# 优化：分层 TTL
CACHE_TTL = {
    "meta": 86400 * 7,      # 元数据 7 天
    "vessel_detail": 3600,   # 船舶详情 1 小时
    "statistic": 1800,       # 统计 30 分钟
    "optimization": 3600,    # 优化 1 小时
}
```

### 2.3 航线优化异步化

**当前**：`POST /route-optimization/plan-all` 同步计算，最长需 90 秒以上，占用 worker 进程。

**优化方案**：

```
POST /route-optimization/plan-all
  → 返回 { task_id, status: "pending" }  (立即响应 <1s)

GET /route-optimization/task/{task_id}/status
  → 返回 { status: "running" | "completed" | "failed", progress: 0.65 }

GET /route-optimization/task/{task_id}/result
  → 返回计算结果
```

实现方案：

1. 使用 `asyncio.create_task()` 或 `concurrent.futures.ProcessPoolExecutor`
2. 任务状态与结果存入 Redis（TTL 1h）
3. 前端改为轮询或 WebSocket 推送

### 2.4 数据库连接池优化

```python
# 当前 database.py 使用默认连接池参数
engine = create_engine(settings.database_url)

# 优化：显式配置连接池
engine = create_engine(
    settings.database_url,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,      # 断线重连
    pool_recycle=3600,        # 1h 回收连接
    echo=settings.debug,
)
```

### 2.5 重型计算加速

- 航线图构建已使用 `numba @njit`，维持现状
- `CII` 计算轻量，无需优化
- 数据清洗管线（`data_preparation()`）考虑使用 Pandas vectorized 操作替代行级循环
- pickle 图文件（数百 MB）考虑改用 `pickle.HIGHEST_PROTOCOL` + LZ4 压缩减少 I/O 时间
