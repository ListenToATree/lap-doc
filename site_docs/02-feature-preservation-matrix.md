# 功能保留矩阵

## 使用说明

- ✅ **必须保留**：重构后必须完整保留的核心功能，回归测试强制覆盖
- 🔧 **可优化**：功能保留但实现方式需改进
- ⛔ **可下线**：确认废弃或无后端支撑，可安全移除

---

## A. 用户与认证

| 功能 | 前端入口 | 后端端点 | 判定 | 保护策略 |
|------|----------|----------|------|----------|
| 用户注册 | `Register/index.vue` → `register()` | `POST /user/register` | ✅ 必须保留 | 回归用例覆盖 |
| 用户登录 | `Login/index.vue` → `login()` | `POST /user/login` | ✅ 必须保留 | 回归用例覆盖 |
| 用户列表查询 | 管理页面 | `GET /user` | ✅ 必须保留 | 需补充认证 |
| 用户详情/编辑/删除 | 管理页面 | `GET/PUT/DELETE /user/{id}` | ✅ 必须保留 | 需补充认证 |

## B. 公司管理

| 功能 | 前端入口 | 后端端点 | 判定 | 保护策略 |
|------|----------|----------|------|----------|
| 公司列表 | `Home/` → `getCompany()` | `GET /company` | ✅ 必须保留 | 回归用例覆盖 |
| 新增公司 | `Home/addDialog.vue` → `setCompany()` | `POST /company` | ✅ 必须保留 | 需补充认证 |
| 公司详情/编辑/删除 | `Home/` | `GET/PUT/DELETE /company/{id}` | ✅ 必须保留 | 需补充认证 |
| 公司下属船舶 | `Home/` → `getCompanyShip()` | `GET /vessel`（同 `getVessel`） | 🔧 可优化 | 合并为单一调用 |

## C. 船舶管理

| 功能 | 前端入口 | 后端端点 | 判定 | 保护策略 |
|------|----------|----------|------|----------|
| 船舶列表 | `Home/haveShip.vue` → `getVessel()` | `GET /vessel` | ✅ 必须保留 | 回归用例覆盖 |
| 新增船舶 | `Home/addDialog.vue` → `postVessel()` | `POST /vessel` | ✅ 必须保留 | 含设备/燃料/曲线联合创建 |
| 船舶详情/编辑/删除 | `Home/` | `GET/PUT/DELETE /vessel/{id}` | ✅ 必须保留 | 缓存失效需同步 |
| 元数据：燃料类型 | 全局 → `getFueType()` | `GET /meta/fuel_type` | ✅ 必须保留 | 缓存 24h |
| 元数据：船型 | 全局 → `getShipType()` | `GET /meta/ship_type` | ✅ 必须保留 | 缓存 24h |
| 元数据：时区 | 全局 → `getTimeZone()` | `GET /meta/time_zone` | 🔧 可优化 | 当前 500 不稳定 |
| 元数据：属性/映射/燃料分类 | 分析页面 | `GET /meta/attributes` 等 | ✅ 必须保留 | |

## D. 数据上传

| 功能 | 前端入口 | 后端端点 | 判定 | 保护策略 |
|------|----------|----------|------|----------|
| CSV 标准数据上传 | `Home/uploadDialog.vue` → `uploadData()` | `POST /upload/vessel/{id}/standard` | ✅ 必须保留 | 上传后需清缓存 |
| 上传历史查询 | `Home/historyDialog.vue` → `getUploadHistory()` | `GET /upload/vessel/{id}/history` | ✅ 必须保留 | |
| 日期范围查询 | `Home/` → `getVesselData()` | `GET /statistic/vessel/{id}/date-range` | ✅ 必须保留 | |

## E. 能效统计

| 功能 | 前端入口 | 后端端点 | 判定 | 保护策略 |
|------|----------|----------|------|----------|
| 属性频率分布 | `Analysis/histogram.vue` → `attributeFrequencies()` | `GET /statistic/attribute-frequencies` | ✅ 必须保留 | |
| 属性值查询 | `Analysis/` → `attributeValues()` | `GET /statistic/attribute-values` | ✅ 必须保留 | |
| 属性关系分析 | `Analysis/scatterChart.vue` → `attributeRelation()` | `GET /statistic/attribute-relation` | ✅ 必须保留 | |
| CII 评级 | `Efficiency/` → `vesselCii()` | `GET /statistic/vessel/{id}/cii` | ✅ 必须保留 | 核心业务指标 |
| CII 评级（重复） | 多处 → `shipCii()` | `GET /statistic/vessel/{id}/cii` | 🔧 可优化 | 合并为 `vesselCii` |
| 数据完整度 | `Home/DataCompletenessHeatmap.vue` → `vesselCompleteness()` | `GET /statistic/vessel/{id}/completeness` | ✅ 必须保留 | |
| 每海里油耗 | `Energy/` → `consumptionNmile()` | `GET /statistic/consumption/nmile` | ✅ 必须保留 | |
| 总油耗 | `Energy/` → `consumptionTotal()` | `GET /statistic/consumption/total` | ✅ 必须保留 | |
| 优化 figure | `Optimize/` → `optimizationFigure()` | `GET /statistic/vessel/{id}/optimization-figure` | ⚠️ 存疑 | 后端可能无此端点 |

## F. 优化建议

| 功能 | 前端入口 | 后端端点 | 判定 | 保护策略 |
|------|----------|----------|------|----------|
| 航速优化 | `Optimize/` → `optimizationValues()` | `GET /optimization/optimize-speed/{id}` | ✅ 必须保留 | 前端路径为 `/optimazation/` |
| 吃水差优化 | `Optimize/DraftDifference.vue` → `optimizeTrim()` | `GET /optimization/optimize-trim/{id}` | ✅ 必须保留 | 前端路径为 `/optimazation/` |
| 吃水差数据 | `Optimize/` → `getTrimData()` | `GET /optimization/trim-data/{id}` | ✅ 必须保留 | 前端路径为 `/optimazation/` |

!!! warning "路径拼写不匹配"
    前端 `apis.js` 使用 `/optimazation/`（拼写错误），后端 `main.py` 挂载为 `/optimization/`（正确拼写）。当前通过 `ApiPrefixStripMiddleware` 中间件处理 `/api` 前缀，但 **未处理 `/optimazation/` → `/optimization/` 映射**。需确认生产环境是否有其他兼容机制（如 nginx 重写）或后端路由别名。

## G. 状态提醒

| 功能 | 前端入口 | 后端端点 | 判定 | 保护策略 |
|------|----------|----------|------|----------|
| 提醒值 | `StatusRemind/` → `reminderValues()` | `GET /reminder/{id}/values` | ✅ 必须保留 | |
| 提醒图表 | `StatusRemind/` → `reminderFigure()` | `GET /reminder/{id}/graph` | ✅ 必须保留 | |
| 发动机状态 | `StatusRemind/EngineStatus.vue` → `getEngineStatus()` | `GET /reminder/{id}/engine` | ✅ 必须保留 | |
| 月均功率-SFOC | `StatusRemind/` → `getMonthlyPowerRangesSfoc()` | `GET /reminder/{id}/monthly-power-ranges-sfoc` | ✅ 必须保留 | |

## H. 航线优化

| 功能 | 前端入口 | 后端端点 | 判定 | 保护策略 |
|------|----------|----------|------|----------|
| 全维度规划 | `OptimizeRoute/` → `planAllRoutes()` | `POST /route-optimization/plan-all` | ✅ 必须保留 | 计算密集（90s+ 超时） |
| 最短路径 | `OptimizeRoute/` → `getShortestRoute()` | `POST /route-optimization/get-shortest-route` | ✅ 必须保留 | |
| 航线规划器 | `OptimizeRoute/` → `getoptimizeRoute()` | `POST /route-optimization/ship-route-planner` | ✅ 必须保留 | |
| 历史航线 | `OptimizeRoute/` → `getHistoricalRoutes()` | `POST /route-optimization/historical-routes` | ✅ 必须保留 | |

## I. 计算器

| 功能 | 前端入口 | 后端端点 | 判定 | 保护策略 |
|------|----------|----------|------|----------|
| CII 计算 | `energyEfficiencyCalculator/` → `doCIICompute()` | `POST /calculate/cii` | ✅ 必须保留 | 核心 IMO 合规 |
| EEOI 计算 | `energyEfficiencyCalculator/` → `doEEOICompute()` | `POST /energy-efficiency/eeoi/compute` | ⛔ 可下线 | **后端无实现** |
| DIST 计算 | `energyEfficiencyCalculator/` → `doDISTCompute()` | `POST /energy-efficiency/dist/compute` | ⛔ 可下线 | **后端无实现** |
| TIME 计算 | `energyEfficiencyCalculator/` → `doTIMECompute()` | `POST /energy-efficiency/time/compute` | ⛔ 可下线 | **后端无实现** |

---

## 矩阵统计

| 判定 | 数量 |
|------|------|
| ✅ 必须保留 | 37 |
| 🔧 可优化 | 3 |
| ⛔ 可下线（后端无实现） | 3 |
| ⚠️ 存疑 | 1 |
