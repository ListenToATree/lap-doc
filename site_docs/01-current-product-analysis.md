# 现状分析

## 1. 业务功能全貌

IASNE（船舶能效数据分析智能平台）面向航运企业，提供从数据采集到决策建议的全链路能效管理：

| 功能域 | 子功能 | 状态 |
|--------|--------|------|
| 账户管理 | 注册、登录、JWT 认证 | 已上线 |
| 公司管理 | 公司 CRUD、公司下属船舶查询 | 已上线 |
| 船舶管理 | 船舶 CRUD、设备/燃料/功率曲线配置 | 已上线 |
| 数据上传 | CSV 标准数据上传、上传历史查询 | 已上线 |
| 能效统计 | 属性频率/关系分析、CII 评级、数据完整度、油耗统计 | 已上线 |
| 优化建议 | 航速优化、吃水差优化、优化值查询 | 已上线 |
| 状态提醒 | 船体螺旋桨/发动机状态、月均功率-SFOC | 已上线 |
| 航线优化 | A\* 路径规划、天气修正、最短路径、历史航线 | 已上线 |
| CII 计算器 | IMO CII 评级计算 | 已上线 |
| EEOI/DIST/TIME 计算器 | 前端有调用，后端无实现 | ⚠️ 缺失 |

## 2. 技术栈现状

### 前端（IASNE/）

| 类别 | 技术 | 版本 |
|------|------|------|
| 框架 | Vue 3 | 3.4.15 |
| 构建 | Vite | 5.x |
| UI | Element Plus | 2.7.7 |
| 图表 | ECharts | 5.5.1 |
| 状态管理 | Vuex 4 + vuex-persistedstate | 4.0.2 |
| 路由 | Vue Router 4（Hash 模式） | 4.2.5 |
| HTTP | Axios | 1.6.7 |
| 国际化 | vue-i18n 9 | 9.13.1 |
| 地图 | 百度地图 | JS SDK |
| 适配 | amfe-flexible + postcss-pxtorem | - |
| 日期 | moment.js（~300KB） | - |

### 后端（backend/）

| 类别 | 技术 | 版本 |
|------|------|------|
| 框架 | FastAPI | 0.115+ |
| ORM | SQLModel | 0.0.24 |
| 数据库 | MySQL（PyMySQL） | 5.7+ |
| 缓存 | Redis（fastapi-cache2） | 6.0+ |
| 监控 | prometheus-fastapi-instrumentator | - |
| 算法 | NetworkX、SciPy、NumPy、numba | - |
| 机器学习 | XGBoost | - |
| 气象数据 | xarray、openmeteo-requests | - |
| 地理 | GeoPandas、Shapely | - |
| 认证 | PyJWT + bcrypt | - |
| 运行时 | Python ≥3.12, uv | - |

## 3. 前端各模块职责

### 视图层（`src/views/`，28 个 `.vue` 文件）

| 目录 | 职责 | 文件数 |
|------|------|--------|
| `Login/` | 登录页 | 1 |
| `Register/` | 注册页 | 1 |
| `Home/` | 首页仪表盘：船舶列表、添加/上传弹窗、数据完整度热力图 | 9 |
| `Skeleton/` | 主布局骨架（侧边栏 + 顶栏 + 内容区） | 1 |
| `Efficiency/` | 能效分析图表 | 2 |
| `Energy/` | 能耗图表 | 2 |
| `Analysis/` | 散点图/直方图分析 | 3 |
| `Optimize/` | 航速/吃水差优化 | 2 |
| `OptimizeRoute/` | 航线优化地图 | 1 |
| `StatusRemind/` | 设备状态提醒 | 2 |
| `energyEfficiencyCalculator/` | CII/EEOI 计算器 | 4 |

### 请求层（`src/fetch/`）

| 文件 | 职责 | 问题 |
|------|------|------|
| `http.js` | Axios 实例创建、拦截器、Token 注入 | 双重 Token 头、共享 CancelToken、60 分钟超时、错误拦截器吞 reject |
| `index.js` | httpService 封装 get/post/put/del | Promise 反模式、loading 竞态、DELETE 签名错误 |
| `apis.js` | 40+ API 函数定义 | `/optimazation/` 拼写错误、vesselCii/shipCii 重复、3 个 energy-efficiency 无后端 |

### 状态管理（`src/store/index.js`）

单文件 Vuex Store（无 modules 目录），管理：`language`、`userInfo`、`companyInfo`、`selectShip`、`shipArr`。使用 `sessionStorage` 持久化。存在死 getter `getNaviUserInfo`，`createLogger()` 在生产环境未关闭。

### 路由（`src/router/index.js`）

Hash 模式，核心路由：`/login`、`/register`、`/home`、`/main`（Skeleton 布局）。子路由使用绝对路径导致绕过 Skeleton 布局。`beforeEach` 守卫中 `JSON.parse(sessionStorage)` 无 try-catch，异常时导航崩溃。

## 4. 后端各模块职责

### 活跃代码路径（`app/modules/`）

| 模块 | 路由前缀 | 主要端点 |
|------|----------|----------|
| `meta` | `/meta` | fuel_type, ship_type, time_zone, attributes, attribute_mapping, fuel_type_category |
| `company` | `/company` | CRUD + 公司下属船舶 |
| `user` | `/user` | register, login, CRUD |
| `vessel` | `/vessel` | CRUD（含设备/燃料/功率曲线联合创建） |
| `upload` | `/upload` | CSV 上传 + 上传历史 |
| `statistic` | `/statistic` | 属性分析、CII、完整度、日期范围、油耗 |
| `optimization` | `/optimization` | 航速优化、吃水差优化、优化值 |
| `reminder` | `/reminder` | 状态提醒值、图表、发动机状态、月均功率 |
| `calculate` | `/calculate` | CII 计算器 |
| `route_optimization` | `/route-optimization` | plan-all、最短路径、航线规划、历史航线 |

### 废弃代码（未注册但占仓库空间）

| 路径 | 说明 |
|------|------|
| `app/services/*.py` | 旧 Service 层（直接操作 SQLAlchemy Session） |
| `app/routers/*.py` | 旧路由定义（未在 main.py 注册） |
| `app/entities/*.py` | 旧实体 re-export |
| `app/models/*.py` | 旧模型定义 |
| `app/settings.py` | 旧配置（与 config.py 并存冲突） |
| `app/db.py` | 旧数据库引擎（echo=True 硬编码） |
| `app/core/cii_rating.py` | 旧 CII 算法（年份比较类型 bug） |
| `app/core/Eapiservices.py` 等 | 空文件 |
| `app/core/teee.py` | 100+ 行全注释代码 |

## 5. 已知技术债汇总

### 安全类（P0）

| # | 问题 | 位置 | 严重性 |
|---|------|------|--------|
| S1 | JWT 密钥硬编码默认值 `change-me-in-production` | `backend/app/config.py` | 🔴 严重 |
| S2 | 绝大多数 CRUD 端点无认证保护 | 所有 module router | 🔴 严重 |
| S3 | 动态列名用 `getattr()` 查询，可枚举任意模型字段 | statistic service | 🔴 严重 |
| S4 | 数据库默认凭据 `root:123456` | config.py / settings.py | 🔴 严重 |
| S5 | 生产配置使用 HTTP 明文（无 HTTPS） | `build/config.js` | 🟠 高 |
| S6 | 内部异常详情直接返回给客户端 | upload router | 🟠 高 |

### 架构类（P1）

| # | 问题 | 位置 |
|---|------|------|
| A1 | 后端双套实现（~40% 死代码） | services/ + modules/ |
| A2 | 前端错误拦截器吞 reject，调用方永远收到 undefined | fetch/http.js |
| A3 | HTTP DELETE 方法签名错误（data 传入 config 位） | fetch/index.js |
| A4 | 路由子路径使用绝对路径，绕过 Skeleton 布局 | router/index.js |
| A5 | middleware.py 导入 `app.settings` 而非 `app.config` | core/middleware.py |
| A6 | `VesselDataPerDay.vessel_id` 误标 `primary_key=True` | vessel models |
| A7 | `VesselDataPerDay.date` 类型为 `str` 而非 `date` | vessel models |
| A8 | 前端 `/optimazation/` 拼写 vs 后端 `/optimization/` 挂载 — 路径不匹配 | apis.js ↔ main.py |

### 性能类（P2）

| # | 问题 | 位置 |
|---|------|------|
| P1 | moment.js ~300KB，可替换为 dayjs ~2KB | package.json |
| P2 | 全量注册 Element Plus 图标（~200+ 组件） | main.js |
| P3 | 上传后缓存未失效（TTL 24h） | upload → statistic cache |
| P4 | loading 竞态：并发请求共享同一 loading 状态 | fetch/index.js |
| P5 | 路由图预热 pickle 文件达数百 MB | route_optimization |
