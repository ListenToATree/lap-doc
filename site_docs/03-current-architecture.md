# 现有架构

## 1. 前端目录结构

```
IASNE/
├── public/                     # 静态资源
├── src/
│   ├── main.js                 # 入口：Vue 实例、Element Plus 全量图标注册、amfe-flexible
│   ├── App.vue                 # 根组件：keep-alive（未生效）、国际化、Element Plus locale
│   ├── permission.js           # 路由后置守卫：设置 document.title（实际清空）
│   ├── build/config.js         # 环境配置（dev/uat/production）
│   ├── router/index.js         # Vue Router（Hash 模式），auth 守卫
│   ├── store/index.js          # Vuex Store（单文件，无 modules）
│   ├── fetch/
│   │   ├── http.js             # Axios 实例（拦截器、Token 注入）
│   │   ├── index.js            # httpService 封装（Promise 反模式）
│   │   └── apis.js             # API 函数定义（40+ 导出）
│   ├── views/                  # 28 个页面视图
│   │   ├── Login/              # → /login
│   │   ├── Register/           # → /register
│   │   ├── Home/               # → /home（仪表盘、船舶管理）
│   │   ├── Skeleton/           # → /main（布局骨架）
│   │   ├── Efficiency/         # → /efficiency
│   │   ├── Energy/             # → /energy
│   │   ├── Analysis/           # → /analysis
│   │   ├── Optimize/           # → /optimize
│   │   ├── OptimizeRoute/      # → /optimizeRoute
│   │   ├── StatusRemind/       # → /statusRemind
│   │   └── energyEfficiencyCalculator/  # → /energyEfficiency
│   ├── components/             # 8 个公共组件
│   │   ├── BaseChart.vue       # ECharts 封装
│   │   ├── MapComponent.vue    # 百度地图
│   │   ├── Head.vue            # 顶栏
│   │   ├── Language.vue        # 语言切换
│   │   └── ...
│   ├── locales/                # 国际化（en.js, zh-cn.js）
│   ├── utils/                  # 工具函数（tools.js, validate.js, cacl.js 等）
│   ├── hooks/                  # useCommon.js
│   ├── constants/              # index.js（空文件）
│   ├── lib/                    # unit.js（不完整单位映射）
│   └── assets/                 # 样式、图片
├── package.json                # 项目名 "yb-student"（与产品名不匹配）
├── vite.config.js              # Vite 配置 + proxy
└── postcss.config.js           # 死文件（被 vite.config.js 覆盖）
```

### 组件依赖关系

```
App.vue
 └── router-view
      ├── Login/index.vue
      ├── Register/index.vue
      ├── Home/index.vue
      │    ├── littleShip.vue / emptyShip.vue / haveShip.vue  (条件渲染)
      │    ├── addDialog.vue → postVessel() / setCompany()
      │    ├── uploadDialog.vue → uploadData()
      │    ├── historyDialog.vue → getUploadHistory()
      │    ├── itemContent.vue
      │    └── components/DataCompletenessHeatmap.vue → vesselCompleteness()
      └── Skeleton/index.vue  (主布局)
           ├── Head.vue
           ├── Language.vue
           ├── Efficiency/index.vue     → vesselCii(), shipCii()
           │    └── EfficiencyChart.vue  ← BaseChart.vue
           ├── Energy/index.vue         → consumptionNmile(), consumptionTotal()
           │    └── EnergyChart.vue      ← BaseChart.vue
           ├── Analysis/index.vue       → attributeFrequencies(), attributeRelation()
           │    ├── scatterChart.vue     ← BaseChart.vue
           │    └── histogram.vue        ← BaseChart.vue
           ├── Optimize/index.vue       → optimizationValues()
           │    └── DraftDifference.vue  → optimizeTrim(), getTrimData()
           ├── OptimizeRoute/index.vue  → planAllRoutes(), getShortestRoute()
           │    └── MapComponent.vue     (百度地图)
           ├── StatusRemind/index.vue   → reminderValues(), reminderFigure()
           │    └── EngineStatus.vue     → getEngineStatus()
           └── energyEfficiencyCalculator/index.vue → doCIICompute()
                ├── CiiGradeChart.vue
                ├── CiiView.vue
                └── FlueCF.vue
```

## 2. 后端分层架构

```
backend/app/
├── main.py                 # FastAPI 入口：lifespan、路由注册、Prometheus
├── config.py               # Pydantic Settings（.env 加载）—— 活跃
├── settings.py             # 旧配置 —— 废弃（middleware.py 仍引用）
├── database.py             # SQLModel engine + get_session —— 活跃
├── db.py                   # 旧 engine（echo=True）—— 废弃
├── const.py                # 常量定义
│
├── core/                   # 核心层
│   ├── auth.py             # JWT 令牌创建/验证、TokenDep（未被路由使用）
│   ├── cii.py              # CII 评级计算（IMO 标准，match/case）—— 活跃
│   ├── cii_rating.py       # 旧 CII 计算（类型 bug）—— 废弃
│   ├── data_utils.py       # 数据清洗管线 —— 活跃
│   ├── clean.py            # 旧数据清洗 —— 废弃
│   ├── exceptions.py       # AppError 异常层级
│   ├── logging.py          # 结构化日志配置
│   ├── middleware.py        # CORS + ApiPrefixStrip + CorrelationId
│   ├── models.py           # IntIDModel/TimestampModel 基类
│   ├── schemas.py          # ResponseModel 统一响应
│   ├── repository.py       # BaseRepository 泛型仓库
│   ├── util.py             # 旧工具 —— 废弃
│   ├── upload.py           # 上传处理 —— 废弃
│   ├── Eapiservices.py     # 空文件 —— 废弃
│   ├── Emodels.py          # 空文件 —— 废弃
│   ├── Erouters.py         # 空文件 —— 废弃
│   └── teee.py             # 全注释代码 —— 废弃
│
├── modules/                # 域模块（活跃代码路径）
│   ├── meta/               # 燃料/船型/时区元数据
│   ├── company/            # 公司 CRUD
│   ├── user/               # 用户注册/登录/CRUD
│   ├── vessel/             # 船舶 CRUD + 设备联合
│   ├── upload/             # CSV 上传 + 历史
│   ├── statistic/          # 统计分析
│   ├── optimization/       # 航速/吃水差优化
│   ├── reminder/           # 状态提醒
│   ├── calculate/          # CII 计算器
│   └── route_optimization/ # 航线优化（A*、NetworkX）
│       ├── router.py
│       ├── service.py
│       ├── algorithms.py   # 路径规划核心算法
│       └── models.py       # 航线数据模型
│
├── services/               # 废弃服务层（未注册）
├── routers/                # 废弃路由层（未注册）
├── entities/               # 废弃实体层
├── models/                 # 废弃模型层
├── source/                 # 静态数据源（GEBCO、shapefile）
└── doc/                    # API 文档元数据
```

### 请求/响应流

```
请求 → Prometheus 计量 → ApiPrefixStrip(/api → /) → CORS → CorrelationId(X-ID)
     → FastAPI Router → Depends(get_session) → Service → Repository → SQLModel → MySQL
     → ResponseModel { code, data, message }
     → fastapi-cache2(@cache) → Redis/InMemory
```

## 3. 数据库 ER 关系

```
┌──────────┐     1:N     ┌──────────┐     1:N     ┌─────────────┐     1:N     ┌───────────────┐
│ Company  │────────────▶│  Vessel  │────────────▶│  Equipment  │────────────▶│ EquipmentFuel │
│          │             │          │             │             │             │               │
│ id       │             │ id       │             │ id          │             │ id            │
│ name     │             │ name     │             │ name        │             │ fuel_type     │
│ address  │             │ imo      │             │ vessel_id   │             │ equipment_id  │
│ ...      │             │ company_id│            │ ...         │             │ ...           │
└──────────┘             └──────────┘             └─────────────┘             └───────────────┘
     │ 1:N                    │ 1:N
     ▼                        ├──────────────────────────────────────────┐
┌──────────┐             ┌──────────────────┐  1:N  ┌──────────────────┐│
│   User   │             │ PowerSpeedCurve  │──────▶│    CurveData     ││
│          │             │                  │       │                  ││
│ id       │             │ id               │       │ id               ││
│ username │             │ vessel_id        │       │ curve_id         ││
│ company_id│            │ condition        │       │ speed, power     ││
│ ...      │             └──────────────────┘       └──────────────────┘│
└──────────┘                                                            │
                              │                                         │
                              ▼ 1:N                                     │
                    ┌──────────────────────┐                            │
                    │ VesselStandardData   │◀───────────────────────────┘
                    │ VesselDataPerDay     │  1:N
                    │ VesselOriginalData   │  1:N
                    │ VesselDataUpload     │  1:N
                    │                      │
                    │ vessel_id, date      │
                    │ speed, fuel, draft...│
                    └──────────────────────┘

┌─────────────────────────┐
│ VesselHistoricalVoyage  │  (反范式：含 vessel_id + company_id)
│                         │
│ id, vessel_id           │
│ departure, arrival      │
│ coordinates, weather    │
└─────────────────────────┘
```

**模型问题**：

- `VesselDataPerDay.vessel_id` 同时标记为 `primary_key=True` 和外键，与 `IntIDModel` 基类的 `id` PK 冲突，形成复合主键
- `VesselDataPerDay.date` 类型为 `str` 而非 `date`，查询时需字符串比较
- 删除 Vessel 时，`VesselStandardData` / `VesselOriginalData` / `VesselDataPerDay` 无级联删除，可能产生孤儿数据

## 4. 中间件链路

执行顺序（由外到内）：

```
1. Prometheus Instrumentator  (请求计数、延迟直方图)
2. ApiPrefixStripMiddleware    (strip /api → /)
3. CORSMiddleware              (allow_origins 从 config 读取)
4. CorrelationIdMiddleware     (header X-ID, 截断 8 字符)
5. FastAPI Router Dispatch
```

!!! bug "配置导入错误"
    `middleware.py` 中 `from app.settings import settings` 引用了废弃的 `settings.py`，而非活跃的 `config.py`。这意味着 CORS 白名单可能读取的是旧配置值。

## 5. 外部依赖

| 依赖 | 用途 | 接入方式 |
|------|------|----------|
| Open-Meteo API | 天气数据（风速/风向/海浪） | HTTP GET（`openmeteo-requests`） |
| GEBCO 2023 | 海底地形数据（避浅水区） | 本地 NetCDF 文件 |
| ne_10m_land | 陆地多边形（避陆地） | 本地 shapefile |
| 百度地图 JS SDK | 前端地图渲染 | `<script>` 标签引入 |
| CMEMS 数据 | 海流/海浪预报 | 预下载 NetCDF（`backend/*.nc`） |

## 6. 缓存架构

```
Redis (aioredis)
  └── fastapi-cache2
       ├── @cache(expire=86400)     # 24h：vessel detail, statistic, optimization, reminder
       └── @cache(expire=TTL)       # config.cache_ttl (默认 3600s)
  └── Fallback: InMemoryBackend     # Redis 不可用时自动降级
```

**缓存失效缺陷**：上传新数据后，统计/CII/优化等缓存在 TTL（最长 24h）内仍返回旧值，无主动失效机制。
