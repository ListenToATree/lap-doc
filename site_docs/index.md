# IASNE 产品与技术重构文档

## 文档目标

本套文档用于支持 **IASNE**（前端）与 **backend**（后端）在不丢失现有功能的前提下，进行一次以 **性能提升** 和 **透明度提升** 为核心的重构。

重构范围覆盖：

- 前端：`IASNE/src/**`
- 后端：`backend/app/**`
- 接口契约：`IASNE/src/fetch/apis.js` ↔ `backend/app/modules/*/router.py`

## 核心结论

1. 当前系统已具备完整业务闭环：用户/公司/船舶管理、CSV 数据上传、能效统计、航速/吃水差优化、状态提醒、航线规划、CII 计算器。
2. **安全隐患严重**：JWT 密钥使用硬编码默认值、绝大多数 CRUD 端点无认证保护、存在动态列名导致的潜在信息泄露、生产配置使用 HTTP 明文传输。
3. **代码冗余度高**：后端存在完整的双套实现（`app/services/` + `app/modules/`），仅 `app/modules/` 被 `main.py` 注册生效，旧代码约占 40% 体积。
4. **前端工程化缺陷**：错误被拦截器吞没（不 reject）、HTTP DELETE 方法签名错误、路由子路径使用绝对路径绕过 Skeleton 布局、全量注册 Element Plus 图标。
5. 推荐采用 **"兼容优先 + 渐进替换"** 策略，通过兼容层、双写与灰度逐步完成升级。

## 代码盘点快照

| 维度 | 数量 | 来源 |
|------|------|------|
| 前端视图组件 | 28 个 `.vue` 文件 | `IASNE/src/views/` |
| 前端公共组件 | 8 个 `.vue` 文件 | `IASNE/src/components/` |
| 前端 API 函数 | 40+ 个导出函数 | `IASNE/src/fetch/apis.js` |
| 后端活跃模块路由 | 10 个 | `backend/app/modules/*/router.py` |
| 后端废弃路由 | 10 个 | `backend/app/routers/*.py`（未注册） |
| 后端接口端点 | 约 46 个 | 已注册 router 统计 |
| 数据库实体 | 10+ 个 SQLModel | `backend/app/modules/*/models.py` |
| 核心算法文件 | 6 个 | `backend/app/core/` + `modules/route_optimization/` |

## 阅读路径

1. 先看[《现状分析》](01-current-product-analysis.md)了解业务与技术全貌
2. 再看[《功能保留矩阵》](02-feature-preservation-matrix.md)明确"不能丢的能力"
3. 重点看[《性能重构方案》](05-performance-plan.md)和[《透明度重构方案》](06-transparency-plan.md)
4. 最后按[《迁移路线图》](07-migration-roadmap.md) + [《验收与回归》](08-acceptance-regression.md)执行
5. 接口级细节参阅[《追踪矩阵》](11-api-traceability-matrix.md)和[《回归用例》](12-api-regression-test-cases.md)
