# 接口级追踪矩阵

本矩阵完整映射：**前端 API 函数** → **后端路由端点** → **Service/Repository** → **数据库表/外部数据源**。

---

## A. 账户与组织

| 前端函数 | HTTP 方法 | 前端路径 | 后端端点 | Service | Repository | 数据源 |
|----------|-----------|----------|----------|---------|------------|--------|
| `register()` | POST | `/api/user/register` | `/user/register` | `UserService.create` | `UserRepository` | `user` 表 |
| `login()` | POST | `/api/user/login` | `/user/login` | `UserService.authenticate` | `UserRepository` | `user` 表 |
| `getCompany()` | GET | `/api/company` | `/company` | `CompanyService.list` | `CompanyRepository` | `company` 表 |
| `setCompany()` | POST | `/api/company` | `/company` | `CompanyService.create` | `CompanyRepository` | `company` 表 |
| `getCompanyInfo()` | GET | `/api/company/{id}` | `/company/{id}` | `CompanyService.get` | `CompanyRepository` | `company` 表 |
| `putCompanyInfo()` | PUT | `/api/company/{id}` | `/company/{id}` | `CompanyService.update` | `CompanyRepository` | `company` 表 |
| `delCompanyInfo()` | DELETE | `/api/company/{id}` | `/company/{id}` | `CompanyService.delete` | `CompanyRepository` | `company` 表 |

## B. 船舶与元数据

| 前端函数 | HTTP 方法 | 前端路径 | 后端端点 | Service | Repository | 数据源 |
|----------|-----------|----------|----------|---------|------------|--------|
| `getVessel()` | GET | `/api/vessel` | `/vessel` | `VesselService.list` | `VesselRepository` | `vessel` 表 |
| `postVessel()` | POST | `/api/vessel` | `/vessel` | `VesselService.create` | `VesselRepository` | `vessel`+`equipment`+`equipment_fuel`+`power_speed_curve`+`curve_data` |
| `getVesselInfo()` | GET | `/api/vessel/{id}` | `/vessel/{id}` | `VesselService.get` | `VesselRepository` | `vessel` 表（缓存 1h） |
| `putVesselInfo()` | PUT | `/api/vessel/{id}` | `/vessel/{id}` | `VesselService.update` | `VesselRepository` | `vessel` 表 |
| `delVesselInfo()` | DELETE | `/api/vessel/{id}` | `/vessel/{id}` | `VesselService.delete` | `VesselRepository` | `vessel` 表 |
| `getCompanyShip()` | GET | `/api/vessel` | `/vessel` | `VesselService.list` | `VesselRepository` | `vessel` 表 |
| `getFueType()` | GET | `/api/meta/fuel_type` | `/meta/fuel_type` | 直接 JSON | — | 静态数据 |
| `getShipType()` | GET | `/api/meta/ship_type` | `/meta/ship_type` | 直接 JSON | — | 静态数据 |
| `getTimeZone()` | GET | `/api/meta/time_zone` | `/meta/time_zone` | 直接 JSON | — | 静态数据 |
| `getAttributes()` | GET | `/api/meta/attributes` | `/meta/attributes` | 直接 JSON | — | 静态数据 |
| `getAttributeMapping()` | GET | `/api/meta/attribute_mapping` | `/meta/attribute_mapping` | 直接 JSON | — | 静态数据 |
| `getFuelTypeCategory()` | GET | `/api/meta/fuel_type_category` | `/meta/fuel_type_category` | 直接 JSON | — | 静态数据 |

!!! note "重复调用"
    `getCompanyShip()` 与 `getVessel()` 调用完全相同的端点 `GET /vessel`，应合并为单一函数。

## C. 上传与日期

| 前端函数 | HTTP 方法 | 前端路径 | 后端端点 | Service | Repository | 数据源 |
|----------|-----------|----------|----------|---------|------------|--------|
| `uploadData()` | POST | `/api/upload/vessel/{id}/standard` | `/upload/vessel/{id}/standard` | `UploadService.process` | — | `vessel_standard_data` + `vessel_data_per_day` + `vessel_original_data` + `vessel_data_upload` |
| `getUploadHistory()` | GET | `/api/upload/vessel/{id}/history` | `/upload/vessel/{id}/history` | `UploadService.history` | — | `vessel_data_upload` 表 |
| `getVesselData()` | GET | `/api/statistic/vessel/{id}/date-range` | `/statistic/vessel/{id}/date-range` | `StatisticService` | — | `vessel_data_per_day` 表 |

## D. 统计分析

| 前端函数 | HTTP 方法 | 前端路径 | 后端端点 | Service | Repository | 数据源 |
|----------|-----------|----------|----------|---------|------------|--------|
| `attributeFrequencies()` | GET | `/api/statistic/attribute-frequencies` | `/statistic/attribute-frequencies` | `StatisticService` | — | `vessel_standard_data` |
| `attributeValues()` | GET | `/api/statistic/attribute-values` | `/statistic/attribute-values` | `StatisticService` | — | `vessel_standard_data` |
| `attributeRelation()` | GET | `/api/statistic/attribute-relation` | `/statistic/attribute-relation` | `StatisticService` | — | `vessel_standard_data` |
| `vesselCii()` | GET | `/api/statistic/vessel/{id}/cii` | `/statistic/vessel/{id}/cii` | `StatisticService` → `cii.py` | — | `vessel_data_per_day` + IMO 公式 |
| `vesselCompleteness()` | GET | `/api/statistic/vessel/{id}/completeness` | `/statistic/vessel/{id}/completeness` | `StatisticService` | — | `vessel_data_per_day` |
| `consumptionNmile()` | GET | `/api/statistic/consumption/nmile` | `/statistic/consumption/nmile` | `StatisticService` | — | `vessel_standard_data` |
| `consumptionTotal()` | GET | `/api/statistic/consumption/total` | `/statistic/consumption/total` | `StatisticService` | — | `vessel_standard_data` |
| `shipCii()` | GET | `/api/statistic/vessel/{id}/cii` | `/statistic/vessel/{id}/cii` | `StatisticService` → `cii.py` | — | `vessel_data_per_day` + IMO 公式 |

!!! warning "重复函数"
    `vesselCii(param)` 使用 `param.id`，`shipCii(param)` 使用 `param.vessel_id`，两者调用同一后端端点 `GET /statistic/vessel/{id}/cii`。应统一为 `vesselCii()`。

## E. 优化建议与提醒

| 前端函数 | HTTP 方法 | 前端路径 | 后端端点 | Service | Repository | 数据源 |
|----------|-----------|----------|----------|---------|------------|--------|
| `optimizationValues()` | GET | `/api/optimazation/optimize-speed/{id}` | `/optimization/optimize-speed/{id}` | `OptimizationService` | — | `vessel_standard_data` + 拟合算法 |
| `optimizeTrim()` | GET | `/api/optimazation/optimize-trim/{id}` | `/optimization/optimize-trim/{id}` | `OptimizationService` | — | `vessel_standard_data` + 拟合 |
| `getTrimData()` | GET | `/api/optimazation/trim-data/{id}` | `/optimization/trim-data/{id}` | `OptimizationService` | — | `vessel_standard_data` |
| `optimizationFigure()` | GET | `/api/statistic/vessel/{id}/optimization-figure` | ⚠️ 可能未实现 | — | — | — |
| `reminderValues()` | GET | `/api/reminder/{id}/values` | `/reminder/{id}/values` | `ReminderService` | — | `vessel_data_per_day` |
| `reminderFigure()` | GET | `/api/reminder/{id}/graph` | `/reminder/{id}/graph` | `ReminderService` | — | `vessel_data_per_day` |
| `getEngineStatus()` | GET | `/api/reminder/{id}/engine` | `/reminder/{id}/engine` | `ReminderService` | — | `vessel_data_per_day` |
| `getMonthlyPowerRangesSfoc()` | GET | `/api/reminder/{id}/monthly-power-ranges-sfoc` | `/reminder/{id}/monthly-power-ranges-sfoc` | `ReminderService` | — | `vessel_data_per_day` |

!!! danger "路径拼写不匹配"
    前端使用 `/optimazation/`（拼写错误），后端挂载为 `/optimization/`（正确拼写）。中间件 `ApiPrefixStripMiddleware` 仅处理 `/api` 前缀剥离，**不处理** `/optimazation/` → `/optimization/` 映射。需要确认：
    
    1. 生产环境是否有 nginx rewrite 规则做路径修正？
    2. 或后端是否有额外的路由别名注册？
    
    如果以上均无，则优化建议功能在当前架构中可能无法工作。

## F. 航线优化

| 前端函数 | HTTP 方法 | 前端路径 | 后端端点 | Service | Repository | 数据源 |
|----------|-----------|----------|----------|---------|------------|--------|
| `planAllRoutes()` | POST | `/api/route-optimization/plan-all` | `/route-optimization/plan-all` | `RouteOptService.plan_all` | — | GEBCO + Open-Meteo + NetworkX 图 |
| `getShortestRoute()` | POST | `/api/route-optimization/get-shortest-route` | `/route-optimization/get-shortest-route` | `RouteOptService` | — | NetworkX + GEBCO |
| `getoptimizeRoute()` | POST | `/api/route-optimization/ship-route-planner` | `/route-optimization/ship-route-planner` | `RouteOptService` | — | NetworkX + GEBCO + Open-Meteo |
| `getHistoricalRoutes()` | POST | `/api/route-optimization/historical-routes` | `/route-optimization/historical-routes` | `RouteOptService` | — | `vessel_historical_voyage` 表 |

## G. 计算器

| 前端函数 | HTTP 方法 | 前端路径 | 后端端点 | Service | Repository | 数据源 | 状态 |
|----------|-----------|----------|----------|---------|------------|--------|------|
| `doCIICompute()` | POST | `/api/calculate/cii` | `/calculate/cii` | `CalculateService` → `cii.py` | — | IMO 公式 | ✅ 正常 |
| `doEEOICompute()` | POST | `/api/energy-efficiency/eeoi/compute` | ❌ 无对应端点 | — | — | — | 🔴 **后端未实现** |
| `doDISTCompute()` | POST | `/api/energy-efficiency/dist/compute` | ❌ 无对应端点 | — | — | — | 🔴 **后端未实现** |
| `doTIMECompute()` | POST | `/api/energy-efficiency/time/compute` | ❌ 无对应端点 | — | — | — | 🔴 **后端未实现** |

---

## 已知问题汇总

| # | 问题 | 涉及函数 | 严重性 |
|---|------|----------|--------|
| T1 | `/optimazation/` 拼写与后端 `/optimization/` 不匹配 | `optimizationValues`, `optimizeTrim`, `getTrimData` | 🔴 高 |
| T2 | `vesselCii()` 与 `shipCii()` 功能重复 | 两个函数调用同一端点 | 🟡 中 |
| T3 | `getCompanyShip()` 与 `getVessel()` 完全相同 | 同一端点 `GET /vessel` | 🟡 中 |
| T4 | 3 个 energy-efficiency 计算器无后端实现 | `doEEOICompute`, `doDISTCompute`, `doTIMECompute` | 🔴 高 |
| T5 | `optimizationFigure()` 后端可能无对应端点 | `GET /statistic/vessel/{id}/optimization-figure` | 🟡 中 |
| T6 | `getVesselInfo()` URL 中含 `vessel_id` 又通过 params 再传一遍 | 冗余参数 | 🟢 低 |
