# 接口级回归用例

本文档定义结构化回归测试用例，与 `tests/api/` 中的 pytest 骨架对应。

---

## 用例格式说明

| 字段 | 含义 |
|------|------|
| ID | 唯一标识 `TC-{域}{序号}` |
| 端点 | HTTP 方法 + 路径 |
| 前置条件 | 所需认证、数据等 |
| 断言 | HTTP 状态码 + 业务 code + 数据结构 |
| 性能阈值 | P95 响应时间上限 |
| 自动化 | 对应测试文件 |

---

## TC-SM：Smoke & Meta（test_01_smoke_meta.py）

| ID | 端点 | 前置条件 | 断言 | 性能阈值 | 自动化 |
|----|------|----------|------|----------|--------|
| TC-SM01 | `GET /` | 无 | HTTP 200 | ≤200ms | ✅ |
| TC-SM02 | `GET /meta/ship_type` | 无 | HTTP 200, `code=200`, `data` 非空列表 | ≤500ms | ✅ |
| TC-SM03 | `GET /meta/fuel_type` | 无 | HTTP 200, `code=200`, `data` 非空列表 | ≤500ms | ✅ |
| TC-SM04 | `GET /meta/time_zone` | 无 | HTTP 200, `code=200`；若 500 则 skip | ≤500ms | ✅ |
| TC-SM05 | `GET /meta/attributes` | 无 | HTTP 200, `code=200`, `data` 非空 | ≤500ms | ✅ |
| TC-SM06 | `GET /meta/attribute_mapping` | 无 | HTTP 200, `code=200` | ≤500ms | ✅ |
| TC-SM07 | `GET /meta/fuel_type_category` | 无 | HTTP 200, `code=200` | ≤500ms | ✅ |
| TC-SM08 | `GET /api/meta/ship_type` | 无 | HTTP 200（`/api` 前缀兼容） | ≤500ms | ✅ |
| TC-SM09 | `GET /api/` | 无 | HTTP 200（`/api` 前缀兼容） | ≤200ms | ✅ |

---

## TC-OV：Organization & Vessel（test_02_org_vessel.py）

| ID | 端点 | 前置条件 | 断言 | 性能阈值 | 自动化 |
|----|------|----------|------|----------|--------|
| TC-OV01 | `GET /company` | 可选 Token | HTTP 200, `code=200`, `data` 为列表 | ≤500ms | ✅ |
| TC-OV02 | `GET /vessel` | 可选 Token | HTTP 200, `code=200`, `data` 为列表 | ≤500ms | ✅ |
| TC-OV03 | `GET /user` | 需 Token | HTTP 200（有 Token）/ 200 或 401（无 Token） | ≤500ms | ✅ |

---

## TC-SR：Statistics, Reminder & Calculator（test_03_stat_reminder_calc.py）

| ID | 端点 | 前置条件 | 断言 | 性能阈值 | 自动化 |
|----|------|----------|------|----------|--------|
| TC-SR01 | `GET /statistic/vessel/{id}/cii` | vessel_id=1 | HTTP 200, `code=200` | ≤2000ms | ✅ |
| TC-SR02 | `GET /statistic/vessel/{id}/completeness` | vessel_id=1 | HTTP 200, `code=200` | ≤2000ms | ✅ |
| TC-SR03 | `GET /reminder/{id}/values` | vessel_id=1 | HTTP 200, `code=200` | ≤2000ms | ✅ |
| TC-SR04 | `POST /calculate/cii` | CII 参数 payload | HTTP 200, `code=200`, `data` 含评级 | ≤1000ms | ✅ |

---

## TC-RO：Route Optimization（test_04_route_optimization.py）

| ID | 端点 | 前置条件 | 断言 | 性能阈值 | 自动化 |
|----|------|----------|------|----------|--------|
| TC-RO01 | `POST /route-optimization/plan-all` | 起止坐标 payload | HTTP 200, `code=200`, `data` 含路径坐标 | ≤90s | ✅ |

!!! note "超时说明"
    航线优化是计算密集操作，当前同步模式下可能需要 30-90 秒。测试设置 90 秒超时。异步化后应调整为：返回 task_id（≤1s）+ 轮询结果。

---

## TC-FP：Front Proxy（test_05_front_proxy.py）

| ID | 端点 | 前置条件 | 断言 | 性能阈值 | 自动化 |
|----|------|----------|------|----------|--------|
| TC-FP01 | `GET {FRONT_BASE_URL}/api/` | 前端运行中 + `RUN_FRONT_PROXY_TESTS=1` | HTTP 200 | ≤2000ms | ✅（门控） |
| TC-FP02 | `GET {FRONT_BASE_URL}/api/meta/ship_type` | 前端运行中 + `RUN_FRONT_PROXY_TESTS=1` | HTTP 200 | ≤2000ms | ✅（门控） |

---

## TC-CP：兼容性（跨域覆盖）

| ID | 端点 | 前置条件 | 断言 | 性能阈值 | 计划 |
|----|------|----------|------|----------|------|
| TC-CP01 | `GET /api/meta/ship_type` | 无 | HTTP 200（/api 前缀兼容） | ≤500ms | 已覆盖于 TC-SM08 |
| TC-CP02 | `GET /optimazation/optimize-speed/1` | vessel_id=1 | HTTP 200（拼写兼容） | ≤2000ms | Phase 1 后补充 |
| TC-CP03 | `GET /api/optimazation/optimize-speed/1` | vessel_id=1 | HTTP 200（双重兼容） | ≤2000ms | Phase 1 后补充 |

---

## 用例统计

| 分组 | 用例数 | 自动化 | 计划补充 |
|------|--------|--------|----------|
| Smoke & Meta | 9 | 9 | 0 |
| Org & Vessel | 3 | 3 | 0 |
| Statistics & Calc | 4 | 4 | 0 |
| Route Optimization | 1 | 1 | 0 |
| Front Proxy | 2 | 2（门控） | 0 |
| 兼容性 | 3 | 1（已覆盖） | 2 |
| **合计** | **22** | **20** | **2** |
