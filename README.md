# 泰合玺精油SPA用户画像

## 🛠️ 技术栈

- **Frontend**: React 18 + TypeScript + Vite + Ant Design 5.x + ECharts + React Router
- **Backend**: Python FastAPI + SQLAlchemy + SQLite
- **部署**: Docker + Docker Compose

## 🚀 快速启动 (Docker)

1. 确保 Docker Desktop 已运行
2. 在根目录执行: `docker compose up --build`
3. 访问前端: http://localhost:3859
4. 访问后端文档: http://localhost:8207/docs

## 🧪 测试说明

- **无需登录**，直接访问前端地址即可使用
- 数据为 Seed 数据（约 2000 用户、8 门店、近 2 万条交易）

## 🗃️ 功能介绍

### 核心功能

1. **仪表盘 (Dashboard)**
   - 核心指标概览：总用户数、企微好友数、门店数、总营收、客单价、核心用户占比
   - 会员整体画像：性别分布、年龄分布（饼图）
   - 近 6 个月趋势：营收与消费用户数（柱状图 + 折线图）
   - **门店与用户**：常去门店分布（饼图/条形图）、跨店消费分布、跨店用户占比与人均跨店数

2. **帕累托分析**
   - 帕累托图：用户分组与营收占比、累计占比曲线
   - 分组数据表格：前 10%～100% 用户的用户数、营收、占比

3. **RFM 模型分析**
   - R/F/M 权重说明（30% / 30% / 40%）
   - R、F、M 得分分布图、用户类型分布图
   - R×F 热力图

4. **用户分类**
   - 分类概览：核心用户群、潜力用户群、低价值用户群的数量、占比、营收贡献（饼图 + 表格）
   - **分类对比**：三类在用户数、营收、客单价、人均频次等维度的对比柱状图
   - 分类详情与运营策略：各子类特征、策略说明

5. **用户画像详情**
   - 核心用户画像：近 365 天消费+频次分 5 档
   - 潜力用户画像、低价值用户画像：各子类特征与运营策略

6. **企微价值分层**
   - 企微好友总数、高价值用户数与占比
   - 价值分层分布（高/中高/中/中低/低）：综合分 = 互动×0.3 + 转化×0.4 + 社交/100×0.3
   - 分层饼图/柱状图与数据表格

7. **贡献度分析**
   - 营收 / 利润 / 增长 / 转介绍四类贡献概览（Top20% 人数、转介绍 Top 数等）
   - 营收贡献：帕累托图与分组表格
   - 利润贡献：按用户利润分组帕累托
   - 增长贡献：近 6 月 vs 前 6 月消费增长分组
   - 转介绍：带新人数与带新消费 Top 列表

8. **会员生命周期**
   - 会员等级分布（铜牌/银牌/金牌/钻石等）
   - 流失风险：最近消费间隔分段、高流失人数与占比
   - 降级风险：消费下滑或长期未消费用户列表与占比
   - 升级速度：各等级在会时长/升级速度
   - 权益使用：储值、卡项、积分使用概况

9. **行为偏好**
   - 预约习惯：预约渠道分布、时段分布（上午/下午/晚上/其他）、取消率
   - 技师偏好：固定技师率、技师偏好 Top N、评价分布（1～5 星）
   - 支付偏好：支付方式占比、储值用户占比、优惠券使用率

### 技术特点

- **零依赖部署**：只需 Docker 即可运行，无需安装 Node、Python 等环境
- **数据持久化**：SQLite 数据库文件挂载到宿主机 `./backend/data`，重启容器数据不丢失
- **现代化 UI**：Ant Design + ECharts，响应式布局，支持 PC 与移动端（移动端导航抽屉、图表横轴旋转防遮挡）
- **真实数据**：核心逻辑无 Mock，全部通过 SQLAlchemy ORM 读写数据库，Seed 自动填数据

## 📁 项目结构

```
taihexiUserPortrait-3859/
├── README.md                     # 项目说明文档
├── docker-compose.yml            # Docker 编排（前端 3859，后端 8207）
├── doc/                          # 需求、设计、任务清单
│   ├── 问题核查与实现方案.md       # 7 项需求缺口核查与实现方案
│   ├── 开发设计方案-缺口功能.md   # 缺口功能阶段设计、接口与前端方案
│   ├── 开发任务清单-缺口功能.md   # 缺口功能 TodoList（阶段一～四）
│   ├── 需求说明文档.md
│   ├── 开发设计文档.md
│   └── ...
├── frontend/
│   ├── Dockerfile                 # 多阶段：Node 构建 → nginx 静态
│   ├── src/
│   │   ├── api/                  # API 请求封装（client.ts）
│   │   ├── components/           # 公共组件（ErrorBoundary 等）
│   │   ├── hooks/                # useWindowSize、useIsMobile 等
│   │   ├── pages/                # 页面
│   │   │   ├── Dashboard.tsx     # 仪表盘（含门店与用户）
│   │   │   ├── Pareto.tsx
│   │   │   ├── Rfm.tsx
│   │   │   ├── Segments.tsx      # 用户分类（含分类对比）
│   │   │   ├── Portrait.tsx
│   │   │   ├── WecomValue.tsx    # 企微价值分层
│   │   │   ├── Contribution.tsx # 贡献度分析
│   │   │   ├── MemberLifecycle.tsx # 会员生命周期
│   │   │   └── Behavior.tsx      # 行为偏好（预约/技师/支付）
│   │   ├── styles/               # 图表等样式
│   │   ├── App.tsx
│   │   └── main.tsx
│   └── package.json
└── backend/
    ├── Dockerfile
    ├── run_seed.py               # Seed 入口（含增量回填）
    ├── data/                     # SQLite 数据（Volume 挂载）
    ├── app/
    │   ├── database.py           # 连接、init_db、SQLite 轻量迁移（ADD COLUMN）
    │   ├── models.py             # Store, User, Transaction, WecomStats, Segment*, RfmScore,
    │   │                         # MemberLevelDefinition, Therapist, Appointment 等
    │   ├── seed.py               # 数据 + 增量回填（等级/转介绍/会员/技师/预约/支付）
    │   ├── main.py               # FastAPI 入口、CORS、路由挂载
    │   └── routers/
    │       ├── dashboard.py
    │       ├── pareto.py
    │       ├── rfm.py
    │       ├── segments.py       # 含 /comparison 分类对比
    │       ├── portrait.py
    │       ├── wecom.py          # 企微价值分层
    │       ├── store_relation.py # 门店与用户（常去门店、跨店）
    │       ├── contribution.py   # 贡献度（营收/利润/增长/转介绍）
    │       ├── member_lifecycle.py # 会员生命周期
    │       └── behavior.py       # 行为偏好（预约/技师/支付）
    └── requirements.txt
```

## 🔧 开发环境

### 前端开发

```bash
cd frontend
npm install
npm run dev
```

开发服务器端口 3859，`/api` 代理到后端 8207。

### 后端开发

```bash
cd backend
pip install -r requirements.txt
python run_seed.py
uvicorn app.main:app --reload --port 8207
```

## 📝 API 文档

启动后端服务后，访问 http://localhost:8207/docs 查看 Swagger API 文档。

## 🐳 Docker 配置

- **前端端口**: 3859
- **后端端口**: 8207
- **数据库**: SQLite（挂载到 `./backend/data/user_portrait.db`）

### 清理 Docker 缓存并重新构建

当需要清理 Docker 缓存并重新构建镜像时，可以使用以下命令：

#### 方法一：清理构建缓存并重新构建（推荐）

```bash
# 停止并删除容器
docker compose down

# 清理构建缓存并重新构建（不删除镜像）
docker compose build --no-cache

# 启动服务
docker compose up -d
```

#### 方法二：完全清理（包括镜像）

```bash
# 停止并删除容器、网络
docker compose down

# 删除项目相关的镜像（使用 docker images 查看，通常为 <目录名>_backend 与 <目录名>_frontend）
docker rmi <backend镜像名> <frontend镜像名>

# 清理所有未使用的构建缓存
docker builder prune -f

# 重新构建并启动
docker compose up --build
```

**注意事项**：
- 方法一：只清理构建缓存，保留镜像，速度较快
- 方法二：删除项目镜像，清理构建缓存，适合需要完全重建的场景
- 数据文件（`./backend/data`）不会被删除，因为使用了 volume 挂载

## 📄 许可证

MIT

---

**项目作者**: jiajing(jiajing@163.com)  
**最后更新**: 2026-03-06  

**修订历史**: v1 初版 | v2 补充功能介绍、项目结构、开发环境、Docker 配置与清理说明 | v3 新增 doc 缺口文档链接与说明 | v4 补充缺口功能说明（用户类型对比、企微价值分层、门店与用户、贡献度分析、会员生命周期、行为偏好）及更新项目结构（新增路由与页面）
