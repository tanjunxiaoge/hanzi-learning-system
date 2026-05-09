# 家庭汉字学习系统

为家庭环境设计的汉字学习数字化系统，帮助 3-8 岁儿童高效、有趣地学习汉字。支持多孩子管理、SM-2 间隔重复复习算法、趣味测试和激励机制。

## 项目结构

```
hanzi-learning-system/
├── backend/                  # Django + DRF 后端 API
│   ├── accounts/             # 用户管理（家长/孩子）
│   ├── hanzi_library/        # 汉字库管理
│   ├── learning/             # 学习台账 + SM-2 算法
│   ├── testing/              # 测试模块
│   ├── rewards/              # 激励系统
│   └── config/               # Django 配置
├── frontend-pc/              # React + Ant Design PC 管理端
│   └── src/pages/            # 仪表盘/台账/字库/报告
├── mobile/                   # Flutter 移动端 App
│   └── lib/screens/          # 学习/测试/台账/激励
├── docker-compose.yml        # 一键部署
└── nginx.conf                # Nginx 配置
```

## 技术栈

| 层级 | 技术 |
|------|------|
| 移动端 | Flutter (iOS/Android) |
| PC 管理端 | React 18 + Ant Design 5 + ECharts |
| 后端 | Python Django 4 + Django REST Framework |
| 数据库 | PostgreSQL 16 + Redis 7 |
| 部署 | Docker + Nginx + Gunicorn |

## 快速开始

### Docker 部署（推荐）

```bash
# 1. 克隆项目
git clone https://github.com/your-username/hanzi-learning-system.git
cd hanzi-learning-system

# 2. 启动所有服务
docker-compose up -d

# 3. 创建管理员账号
docker-compose exec backend python manage.py createsuperuser

# 4. 导入汉字库种子数据
docker-compose exec backend python manage.py seed_hanzi

# 5. 访问
# - API 文档: http://localhost:8000/api/docs/
# - Django Admin: http://localhost:8000/admin/
# - PC 管理端: http://localhost:3000 (需单独启动前端)
```

### 本地开发

**后端:**

```bash
cd backend
pip install -r requirements.txt
# 确保 PostgreSQL 和 Redis 已运行
python manage.py migrate
python manage.py seed_hanzi
python manage.py runserver
```

**PC 管理端:**

```bash
cd frontend-pc
npm install
npm run dev
```

**移动端:**

```bash
cd mobile
flutter pub get
flutter run
```

## 核心功能

### 学习管理
- 根据年龄（3岁/8岁）差异化推荐学习内容
- SM-2 间隔重复算法确保高效复习
- 自动追踪掌握度（0-100分），60分以上"学习中"，85分以上"已掌握"

### 测试系统
- 听音选字、看图选字、拼字游戏、填空测验
- 智能出题：70%来自"学习中"，30%来自"待复习"
- 答错自动加入复习队列

### 激励系统
- 每日签到获得积分（连续签到递增奖励）
- 积分兑换虚拟徽章
- 家庭内排行榜

### 家长管理
- 多孩子档案管理
- 台账导入/导出（Excel/CSV）
- 学习报告与趋势图（ECharts可视化）
- 自定义字库管理

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/learning/child/{id}/today-study/ | 今日推荐 |
| POST | /api/learning/child/{id}/records/{rid}/feedback/ | 学习反馈 |
| GET | /api/learning/child/{id}/ledger/ | 生字台账 |
| POST | /api/testing/child/{id}/generate/ | 生成测试题 |
| POST | /api/testing/child/{id}/submit/ | 提交测试 |
| GET | /api/rewards/child/{id}/profile/ | 奖励档案 |
| POST | /api/rewards/child/{id}/checkin/ | 每日签到 |

完整 API 文档请访问 `/api/docs/` (Swagger UI)

## 许可证

MIT License
