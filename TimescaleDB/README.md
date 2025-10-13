# TecherAI 事件处理系统 - 完整使用说明



## 📋 目录



1. [系统概述](#系统概述)

2. [功能特性](#功能特?

3. [系统架构](#系统架构)

4. [环境要求](#环境要求)

5. [安装配置](#安装配置)

6. [API 接口说明](#api-接口说明)

7. [使用示例](#使用示例)

8. [开发指南](#开发指?

9. [测试运行](#测试运行)

10. [监控部署](#监控部署)

11. [故障排除](#故障排除)



## 🎯 系统概述



TecherAI 事件处理系统是一个基?FastAPI ?TimescaleDB 的高性能教室事件数据处理平台。系统专为教育场景设计，能够实时收集、存储和分析教室内的各种事件数据，为智能教育提供数据支撑?

### 核心价?- **实时事件处理**: 支持高并发的事件数据接收和处?- **时序数据存储**: 基于 TimescaleDB 的高效时序数据管?- **完整监控体系**: 集成 Prometheus + Grafana 监控方案

- **异步架构**: 基于 Python asyncio 的高性能异步处理

- **RESTful API**: 标准化的 API 接口设计



## ?功能特?

### 🔥 核心功能

- **事件数据管理**

  - 单个事件创建和批量事件处?  - 灵活的事件类型和数据结构支持

  - 基于时间戳的事件查询和过?  - 事件统计和分析功?

- **高性能存储**

  - TimescaleDB 超表优化的时序数据存?  - 自动分区和数据压?  - 复合索引优化查询性能

  - 异步数据库连接池管理



- **监控和指?*

  - Prometheus 指标收集

  - 事件处理延迟监控

  - 错误率和成功率统?  - Grafana 可视化仪表板



- **开发友?*

  - 完整的类型注解和文档

  - 自动化测试覆?  - 结构化日志记?  - 热重载开发支?

## 🏗?系统架构



```

┌─────────────────?   ┌─────────────────?   ┌─────────────────??  Client Apps   │───▶│   FastAPI App   │───▶│  TimescaleDB    ??                ?   ?                ?   ?                ??- Web Frontend  ?   ?- Event API     ?   ?- Event Storage ??- Mobile Apps   ?   ?- Monitoring    ?   ?- Time Series   ??- IoT Devices   ?   ?- Validation    ?   ?- Indexing      ?└─────────────────?   └─────────────────?   └─────────────────?                                ?                                ?                       ┌─────────────────?                       ?  Monitoring    ?                       ?                ?                       ?- Prometheus    ?                       ?- Grafana       ?                       ?- Alerting      ?                       └─────────────────?```



### 技术栈

- **后端框架**: FastAPI 0.104.1

- **数据?*: PostgreSQL + TimescaleDB

- **异步处理**: Python asyncio + asyncpg

- **监控**: Prometheus + Grafana

- **测试**: pytest + pytest-asyncio

- **日志**: structlog

- **部署**: Docker + Docker Compose



## 💻 环境要求



### 系统要求

- **操作系统**: Linux (推荐 Ubuntu 20.04+)

- **Python**: 3.8+

- **数据?*: PostgreSQL 13+ with TimescaleDB 2.0+

- **内存**: 最?2GB，推?4GB+

- **存储**: 最?10GB 可用空间



### 依赖软件

- Docker 20.10+

- Docker Compose 2.0+

- Git

- curl (用于 API 测试)



## 🚀 快速开?

### 1. 克隆项目

```bash

git clone <repository-url>

cd techerai

```



### 2. 环境配置

```bash

# 复制环境变量模板

cp .env.example .env



# 编辑环境变量（根据实际情况修改）

nano .env

```



### 3. 使用 Docker Compose 启动（推荐）

```bash

# 启动 TimescaleDB 数据?docker-compose up -d



# 等待数据库启动完成（?0秒）

sleep 30



# 运行数据库迁?python3 -m alembic upgrade head



# 启动应用服务

python3 -m uvicorn src.services.api.app:app --host 0.0.0.0 --port 8000 --reload

```



### 4. 验证安装

```bash

# 检查API服务状?curl http://localhost:8000/health



# 查看API文档

open http://localhost:8000/docs

```



### 3. 关键配置项说?

#### 数据库配?```bash

# PostgreSQL 连接字符?(TimescaleDB)

DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/timescaledb



# 连接池配?DB_POOL_SIZE=10          # 连接池大?DB_MAX_OVERFLOW=20       # 最大溢出连接数

DB_POOL_TIMEOUT=30       # 连接超时时间(?

DB_POOL_RECYCLE=3600     # 连接回收时间(?

```



#### 生产环境 TimescaleDB（内网）

> 提供?Backend 团队进行联调?PoC，服务器位于内网，仅限可信网络访问?

| 项目 | ?|

| --- | --- |

| 主机 IP | `172.18.42.33` |

| 数据库端?| `5432` |

| 用户?| `root` |

| 密码 | `123456` |

| 默认?| `timescaledb` |



连接示例?```bash

export DATABASE_URL="postgresql+asyncpg://root:123456@172.18.42.33:5432/timescaledb"

python -m alembic upgrade head

```



> ⚠️ 建议后续将敏感信息迁移到环境变量或密钥管理服务；当前为内网调试用途，请勿暴露至公网?

#### 应用配置

```bash

# 基本配置

APP_NAME=TecherAI Event Processing System

APP_VERSION=1.0.0

DEBUG=false              # 生产环境设为 false

LOG_LEVEL=INFO          # DEBUG, INFO, WARNING, ERROR



# 服务器配?HOST=0.0.0.0            # 监听地址

PORT=8000               # 监听端口

WORKERS=1               # 工作进程?

# 监控配置

PROMETHEUS_ENABLED=true  # 启用 Prometheus 指标

METRICS_PATH=/metrics   # 指标端点路径

```



#### 安全配置

```bash

# CORS 配置

CORS_ORIGINS=["http://localhost:3000", "http://localhost:8080"]

CORS_ALLOW_CREDENTIALS=true

CORS_ALLOW_METHODS=["GET", "POST", "PUT", "DELETE", "OPTIONS"]

CORS_ALLOW_HEADERS=["*"]

```



### 4. 数据库初始化



#### 使用 Docker Compose（推荐）

```bash

# 启动 TimescaleDB 容器

docker-compose up -d



# 检查数据库状?docker-compose logs timescaledb

```



#### 手动安装 TimescaleDB

```bash

# Ubuntu/Debian

sudo apt-get update

sudo apt-get install postgresql-13 postgresql-13-timescaledb



# 启用 TimescaleDB 扩展

sudo -u postgres psql -c "CREATE EXTENSION IF NOT EXISTS timescaledb;"



# 创建数据?sudo -u postgres createdb timescaledb

```



#### 运行数据库迁?```bash

# 安装 Python 依赖

pip install -r requirements/dev.txt



# 运行 Alembic 迁移

python3 -m alembic upgrade head



# 验证表结?python3 -c "

from src.database.connection import get_database_url

import asyncpg

import asyncio



async def check_tables():

    conn = await asyncpg.connect(get_database_url())

    tables = await conn.fetch(\"SELECT tablename FROM pg_tables WHERE schemaname='public'\")

    print('数据库表:', [t['tablename'] for t in tables])

    await conn.close()



asyncio.run(check_tables())

"

```



### 数据库快速配?

根据您提供的数据库信息，系统已配置为使用以下连接参数?

```bash

# 数据库连接信?用户? postgres

密码: password  

数据? timescaledb

主机: localhost

端口: 5432

```



完整的连接字符串?```bash

DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/timescaledb

```



### 4. 安装依赖

```bash

# 安装 Python 依赖

pip install -r requirements/dev.txt

```



### 数据库验?

在启动应用之前，请确?TimescaleDB 数据库可以正常连接：



```bash

# 测试数据库连?PGPASSWORD=password psql -h localhost -U postgres -d timescaledb -c "SELECT version();"



# 验证 TimescaleDB 扩展

PGPASSWORD=password psql -h localhost -U postgres -d timescaledb -c "SELECT * FROM pg_extension WHERE extname='timescaledb';"

```



**如果TimescaleDB扩展未安装，请按以下步骤安装?*



```bash

# 1. 添加TimescaleDB官方仓库

echo "deb https://packagecloud.io/timescale/timescaledb/ubuntu/ $(lsb_release -c -s) main" | sudo tee /etc/apt/sources.list.d/timescaledb.list



# 2. 添加GPG密钥

wget --quiet -O - https://packagecloud.io/timescale/timescaledb/gpgkey | sudo apt-key add -



# 3. 更新包列表并安装TimescaleDB

sudo apt update && sudo apt install -y timescaledb-2-postgresql-12



# 4. 优化PostgreSQL配置

sudo timescaledb-tune --quiet --yes



# 5. 重启PostgreSQL服务

sudo service postgresql restart



# 6. 创建TimescaleDB扩展

PGPASSWORD=password psql -h localhost -U postgres -d timescaledb -c "CREATE EXTENSION IF NOT EXISTS timescaledb;"

```



如果数据库连接失败，请检查：

1. PostgreSQL 服务是否正在运行：`ps aux | grep postgres`

2. TimescaleDB 扩展是否已安?3. 数据?`timescaledb` 是否存在

4. 用户 `postgres` 是否有访问权?5. PostgreSQL是否监听5432端口：`netstat -tlnp | grep 5432`



### 5. 数据库初始化

```bash

# 运行数据库迁?python run.py --migrate



# 或者手动运行迁?alembic upgrade head

```



### 6. 启动服务

```bash

# 开发模式启?python run.py



# 或者使?uvicorn 直接启动

uvicorn src.services.api.app:app --host 0.0.0.0 --port 8000 --reload

```



## 📚 API 接口说明



### 基础信息

- **Base URL**: `http://localhost:8000`

- **API 文档**: `http://localhost:8000/docs` (Swagger UI)

- **健康检?*: `http://localhost:8000/health`

- **监控指标**: `http://localhost:8000/metrics` (Prometheus)



### 事件管理 API



#### 1. 提交课堂检测批次

```http

POST /events

Content-Type: application/json



{

  "sessionId": "session-20241001-01",

  "detections": [

    {

      "teacherId": "teacher-123",

      "classId": "class-301",

      "studentId": "student-17",

      "actionType": "praise",

      "actionValue": "回答正确",

      "text": "很好，保持专注",

      "asrConfidence": 0.91,

      "startIndex": 420,

      "endIndex": 421,

      "startMs": 8400,

      "endMs": 8420,

      "audioRef": "session-20241001-01-000420",

      "visibilityScope": "teacher_only",

      "metadata": {

        "energy": 0.78,

        "stt_window_ms": 600

      }

    }

  ]

}

```



**响应示例**:

```json

{

  "sessionId": "session-20241001-01",

  "summary": {

    "total": 1,

    "accepted": 1,

    "rejected": 0,

    "acceptanceRate": 1.0

  },

  "events": [

    {

      "actionType": "praise",

      "teacherId": "teacher-123",

      "classId": "class-301",

      "studentId": "student-17",

      "actionValue": "回答正确",

      "text": "很好，保持专注",

      "asrConfidence": 0.91,

      "visibilityScope": "teacher_only",

      "createdAt": "2024-10-01T08:15:12.345000Z",

      "startIndex": 420,

      "endIndex": 421,

      "startMs": 8400,

      "endMs": 8420,

      "audioRef": "session-20241001-01-000420",

      "metadata": {

        "energy": 0.78,

        "stt_window_ms": 600

      }

    }

  ],

  "storageIds": [

    "evt_session-20241001-01_000420"

  ]

}

```



#### 2. 批量创建事件

- 推荐使用同一个 `sessionId` 携带多条 `detections`，服务端会一次性入库并返回 `storageIds`。

- 如需拆分批次，可多次调用 `POST /events`，每批最多建议 200 条以控制延迟。



#### 3. 查询事件列表

```http

GET /events?classId=class-301&actionType=praise&visibilityScope=teacher_only&limit=100&offset=0

```



**查询参数**:

- `classId` (可选): 班级过滤

- `sessionId` (可选): 会话过滤

- `actionType` (可选): 事件类型过滤

- `visibilityScope` (可选): 可见范围过滤（teacher_only / staff / guardian）

- `limit` (可选): 返回数量限制 (1-1000，默认100)

- `offset` (可选): 偏移量(默认0)



### 错误处理



#### 常见错误?- `400 Bad Request`: 请求参数错误

- `422 Unprocessable Entity`: 数据验证失败

- `500 Internal Server Error`: 服务器内部错?

#### 错误响应格式

```json

{

  "detail": "数据验证失败: actionType不能为空"

}

```



### 请求验证规则



#### 事件数据验证

- `teacherId`: 必填，非空字符串（≤64 字符）

- `classId`: 必填，非空字符串（≤64 字符）

- `studentId`: 可选字符串（≤64 字符）

- `actionType`: 必填，限定枚举值（speech / wake_word / praise / reminder / question / note / other）

- `text`: 必填，非空字符串

- `asrConfidence`: 必填，数值范围 0–1

- `visibilityScope`: 必填，限定枚举（teacher_only / staff / guardian）

- `metadata`: 可选 JSON 对象，键需符合白名单约束

#### 批量请求限制

- 最大批量数? 1000个事?- 事件列表不能为空

- 每个事件都需要通过单独验证



### 监控接口



#### Prometheus 指标

```http

GET /metrics

```

提供 Prometheus 格式的监控指标，包括?- `techerai_event_ingested_total`: 事件接收总数

- `techerai_event_ingest_failures_total`: 事件接收失败总数  

- `techerai_event_ingest_latency_ms`: 事件处理延迟



## 🔧 使用示例



### Python 客户端示?```python

import httpx

import asyncio

from datetime import datetime



class TecherAIClient:

    def __init__(self, base_url="http://localhost:8000"):

        self.base_url = base_url

        self.client = httpx.AsyncClient()

    async def ingest_events(self, payload):

        """提交 session 内的检测批次"""

        response = await self.client.post(

            f"{self.base_url}/events",

            json=payload

        )

        return response.json()

    async def get_events(self, **filters):

        """查询事件"""

        response = await self.client.get(

            f"{self.base_url}/events",

            params=filters

        )

        return response.json()

# 使用示例

async def main():

    client = TecherAIClient()

    

    # 创建事件

    payload = {

        "sessionId": "session-20241001-01",

        "detections": [

            {

                "teacherId": "teacher-123",

                "classId": "class-301",

                "studentId": "student-17",

                "actionType": "praise",

                "actionValue": "回答正确",

                "text": "很好，保持专注",

                "asrConfidence": 0.91,

                "startIndex": 420,

                "endIndex": 421,

                "startMs": 8400,

                "endMs": 8420,

                "audioRef": "session-20241001-01-000420",

                "visibilityScope": "teacher_only",

                "metadata": {"energy": 0.78}

            }

        ]

    }

    result = await client.ingest_events(payload)

    print(f"Event created: {result['storageIds'][0]}")

    # 查询事件

    events = await client.get_events(

        classId="class-301",

        actionType="praise",

        visibilityScope="teacher_only",

        limit=10

    )

    print(f"Found {len(events)} events")



if __name__ == "__main__":

    asyncio.run(main())

```



### curl 命令示例

```bash

# 创建事件

curl -X POST "http://localhost:8000/events/" \

  -H "Content-Type: application/json" \

  -d '{

    "actionType": "student_login",

    "classId": "room_001",

    "studentId": "student_123",

    "event_data": {"device": "tablet"},

    "timestamp": "2024-01-15T10:30:00Z"

  }'



# 查询事件

curl "http://localhost:8000/events/?class_id=room_001&limit=5"



# 获取统计信息

curl "http://localhost:8000/events/stats"



# 获取监控指标

curl "http://localhost:8000/metrics"

```



## 👨‍?开发指?

### 项目结构

```

techerai/

├── src/                          # 源代码目??  ├── database/                 # 数据库相??  ?  ├── __init__.py

?  ?  └── connection.py         # 数据库连接管??  ├── models/                   # 数据模型

?  ?  ├── __init__.py

?  ?  └── events.py            # 事件模型定义

?  └── services/                # 服务??      ├── __init__.py

?      ├── event_service.py     # 事件业务逻辑

?      └── api/                 # API ??          ├── __init__.py

?          ├── app.py           # FastAPI 应用

?          └── events.py        # 事件 API 路由

├── tests/                       # 测试代码

?  ├── __init__.py

?  └── test_events.py          # 事件测试

├── alembic/                     # 数据库迁?├── monitoring/                  # 监控配置

├── requirements/                # 依赖管理

├── scripts/                     # 工具脚本

├── .env.example                # 环境变量模板

├── alembic.ini                 # Alembic 配置

├── conftest.py                 # 测试配置

├── docker-compose.monitoring.yml # 监控服务

├── pytest.ini                 # pytest 配置

└── run.py                      # 启动脚本

```



### 代码规范

- **类型注解**: 所有函数和方法必须包含完整的类型注?- **文档字符?*: 使用 Google 风格?docstring

- **异步编程**: 优先使用 async/await 模式

- **错误处理**: 使用结构化异常处理和日志记录

- **测试覆盖**: 新功能必须包含相应的单元测试



### 添加新功?

#### 1. 添加新的事件类型

```python

# ?src/models/events.py 中扩?EventCreate 模型

class EventCreate(BaseModel):

    action_type: str = Field(..., description="事件类型")

    # 添加新字?..

```



#### 2. 添加新的 API 端点

```python

# ?src/services/api/events.py 中添加新路由

@router.post("/new-endpoint")

async def new_endpoint(

    data: NewDataModel,

    event_service: EventService = Depends(get_event_service)

):

    # 实现逻辑...

```



#### 3. 添加新的业务逻辑

```python

# ?src/services/event_service.py 中添加新方法

class EventService:

    async def new_business_method(self, params):

        # 实现业务逻辑...

```



### 数据库迁?```bash

# 创建新迁?alembic revision --autogenerate -m "描述变更内容"



# 应用迁移

alembic upgrade head



# 回滚迁移

alembic downgrade -1

```



## 🧪 测试运行



### 测试环境配置

```bash

# 确保测试数据库可?export DATABASE_URL="postgresql+asyncpg://test_user:test_pass@localhost:5432/test_db"

```



### 运行测试

```bash

# 运行所有测?pytest



# 运行特定测试文件

pytest tests/test_events.py



# 运行测试并显示覆盖率

pytest --cov=src tests/



# 运行测试并生成详细报?pytest -v --tb=short



# 运行特定测试方法

pytest tests/test_events.py::test_create_event -v

```



### API 测试



#### 使用 curl 测试

```bash

# 1. 健康检查
curl -X GET http://localhost:8000/health

# 2. 提交课堂检测批次
curl -X POST http://localhost:8000/events \
  -H "Content-Type: application/json" \
  -d '{
    "sessionId": "session-20241001-01",
    "detections": [
      {
        "teacherId": "teacher-123",
        "classId": "class-301",
        "studentId": "student-17",
        "actionType": "praise",
        "text": "很好，保持专注",
        "asrConfidence": 0.91,
        "startIndex": 420,
        "endIndex": 421,
        "startMs": 8400,
        "endMs": 8420,
        "audioRef": "session-20241001-01-000420",
        "visibilityScope": "teacher_only",
        "metadata": {"energy": 0.78}
      }
    ]
  }'

# 3. 查询事件列表
curl -X GET "http://localhost:8000/events?classId=class-301&actionType=praise&limit=10"

# 4. 获取最新事件
curl -X GET "http://localhost:8000/events/latest?classId=class-301&limit=5"

# 5. 获取统计信息
curl -X GET "http://localhost:8000/events/stats?classId=class-301"

# 6. 查看监控指标
curl -X GET http://localhost:8000/metrics

```

#### 使用 Python 测试脚本

```python

# test_api_manual.py

import asyncio

import aiohttp

import json



async def test_api():

    async with aiohttp.ClientSession() as session:

        # 测试创建事件

        payload = {

            "sessionId": "session-demo-001",

            "detections": [

                {

                    "teacherId": "teacher-demo",

                    "classId": "class-demo",

                    "studentId": "student-demo",

                    "actionType": "note",

                    "text": "测试事件",

                    "asrConfidence": 0.75,

                    "visibilityScope": "teacher_only"

                }

            ]

        }

        async with session.post(

            'http://localhost:8000/events',

            json=payload

        ) as resp:

            result = await resp.json()

            print(f"创建事件结果: {result}")

        # 测试查询事件

        async with session.get(

            'http://localhost:8000/events?classId=class-demo&limit=5'

        ) as resp:

        ) as resp:

            events = await resp.json()

            print(f"查询?{len(events)} 个事?)



if __name__ == "__main__":

    asyncio.run(test_api())

```



### 性能测试



#### 使用 Apache Bench (ab)

```bash

# 安装 ab

sudo apt-get install apache2-utils



# 并发测试事件创建

ab -n 1000 -c 10 -p event_data.json -T application/json \

   http://localhost:8000/events/



# 测试查询性能

ab -n 1000 -c 10 http://localhost:8000/events/?limit=100

```



#### 使用 wrk 进行压力测试

```bash

# 安装 wrk

sudo apt-get install wrk



# 压力测试

wrk -t12 -c400 -d30s --script=post_event.lua http://localhost:8000/events/

```



### 数据库测?

#### TimescaleDB 功能测试

```sql

-- 连接数据?psql -h localhost -U postgres -d timescaledb



-- 检查超表状?SELECT * FROM timescaledb_information.hypertables;



-- 检查分区信?SELECT * FROM timescaledb_information.chunks 

WHERE hypertable_name = 'classroom_events';



-- 性能测试查询

EXPLAIN (ANALYZE, BUFFERS) 

SELECT * FROM classroom_events 

WHERE class_id = 'room_001' 

  AND timestamp >= NOW() - INTERVAL '1 hour'

ORDER BY timestamp DESC 

LIMIT 100;

```



### 集成测试



#### Docker 环境测试

```bash

# 构建并启动完整环?docker-compose up --build -d



# 等待服务启动

sleep 30



# 运行集成测试

python3 test_api_improvements.py



# 检查监控指?curl http://localhost:8000/metrics | grep techerai



# 检?Grafana 仪表?curl -u admin:admin123 http://localhost:3000/api/dashboards/home

```



### 测试类型



#### 单元测试

- 测试单个函数和方法的功能

- 使用 mock 隔离外部依赖

- 快速执行，提供即时反馈



#### 集成测试  

- 测试组件间的交互

- 使用真实的数据库连接

- 验证端到端的功能流程



#### API 测试

- 测试 HTTP 接口的正确?- 验证请求/响应格式

- 测试错误处理和边界条?

### 测试最佳实?- **独立?*: 每个测试应该独立运行

- **可重复?*: 测试结果应该一致可重复

- **清晰?*: 测试名称应该清楚描述测试内容

- **覆盖?*: 确保关键路径都有测试覆盖



## 📊 监控部署



### Prometheus + Grafana 监控系统



#### 1. 启动监控服务

```bash

# 启动 Prometheus ?Grafana

docker-compose -f docker-compose.monitoring.yml up -d



# 验证服务状?docker-compose -f docker-compose.monitoring.yml ps

```



#### 2. 访问监控界面

- **Prometheus**: http://localhost:9090

- **Grafana**: http://localhost:3000

  - 默认用户? `admin`

  - 默认密码: `admin123`



#### 3. Grafana 仪表板配?

##### 自动导入仪表?系统已预配置 TecherAI 专用仪表板，包含以下监控面板?

1. **API 请求速率**: 监控每秒API请求数量

2. **响应时间**: API响应延迟分布

3. **事件摄取速率**: 按事件类型分组的摄取速率

4. **事件摄取失败**: 失败请求统计

5. **请求验证错误**: 验证错误统计

6. **事件摄取延迟**: 事件处理延迟分布

7. **数据库连?*: 数据库连接池状?8. **TimescaleDB 统计**: 超表统计信息



##### 手动导入仪表?如果需要手动导入：

```bash

# 仪表板配置文件位?ls monitoring/grafana/dashboards/



# ?Grafana 中导?# 1. 登录 Grafana

# 2. 点击 "+" -> "Import"

# 3. 上传 techerai-dashboard.json

```



#### 4. 监控指标说明



##### 应用指标

- `techerai_event_ingested_total`: 事件摄取总数（按类型、教室、状态分组）

- `techerai_event_ingest_failures_total`: 事件摄取失败总数

- `techerai_event_ingest_latency_ms`: 事件摄取延迟（毫秒）

- `techerai_request_validation_errors_total`: 请求验证错误总数



##### 系统指标

- `http_requests_total`: HTTP请求总数

- `http_request_duration_seconds`: HTTP请求持续时间

- `process_resident_memory_bytes`: 进程内存使用

- `process_cpu_seconds_total`: CPU使用时间



#### 5. 告警配置



##### Prometheus 告警规则

```yaml

# monitoring/prometheus/alerts.yml

groups:

  - name: techerai_alerts

    rules:

      - alert: HighErrorRate

        expr: rate(techerai_event_ingest_failures_total[5m]) > 0.1

        for: 2m

        labels:

          severity: warning

        annotations:

          summary: "事件摄取错误率过?

          

      - alert: HighLatency

        expr: histogram_quantile(0.95, rate(techerai_event_ingest_latency_ms_bucket[5m])) > 1000

        for: 5m

        labels:

          severity: critical

        annotations:

          summary: "事件摄取延迟过高"

```



##### Grafana 告警通知

1. 配置通知渠道（邮件、Slack、钉钉等?2. 在仪表板面板中设置告警规?3. 测试告警通知



#### 6. 监控最佳实?

##### 关键指标监控

- **可用?*: API健康检查成功率 > 99.9%

- **性能**: P95响应时间 < 500ms

- **错误?*: 错误?< 0.1%

- **吞吐?*: 根据业务需求设定阈?

##### 日志聚合

```bash

# 使用 ELK Stack 或类似工具聚合日?# 配置日志收集器收集应用日?tail -f logs/app.log | grep ERROR

```



##### 容量规划

- 监控数据库存储增长趋?- 监控内存和CPU使用?- 设置资源使用告警阈?

### 关键监控指标



#### 应用指标

- **事件处理?*: 每秒处理的事件数?- **处理延迟**: 事件处理的平均和 P95 延迟

- **错误?*: 失败请求占总请求的比例

- **活跃连接?*: 当前数据库连接数



#### 系统指标

- **CPU 使用?*: 系统 CPU 负载

- **内存使用?*: 内存占用情况

- **磁盘 I/O**: 磁盘读写性能

- **网络流量**: 网络带宽使用情况



### 告警配置

```yaml

# prometheus/alert_rules.yml

groups:

  - name: techerai_alerts

    rules:

      - alert: HighErrorRate

        expr: rate(techerai_event_ingest_failures_total[5m]) > 0.1

        for: 2m

        labels:

          severity: warning

        annotations:

          summary: "TecherAI 错误率过?

          

      - alert: HighLatency

        expr: histogram_quantile(0.95, rate(techerai_event_ingest_latency_ms_bucket[5m])) > 1000

        for: 5m

        labels:

          severity: critical

        annotations:

          summary: "TecherAI 处理延迟过高"

```



## 🔧 故障排除



### 常见问题



#### 1. 数据库连接失?**症状**: `asyncpg.exceptions.ConnectionDoesNotExistError`



**解决方案**:

```bash

# 检查数据库服务状?sudo systemctl status postgresql



# 检查连接字符串

echo $DATABASE_URL



# 测试数据库连?psql $DATABASE_URL -c "SELECT 1;"

```



#### 2. 事件处理延迟?**症状**: API 响应缓慢，监控显示高延迟



**排查步骤**:

1. 检查数据库性能

2. 查看连接池状?3. 分析慢查询日?4. 检查系统资源使?

**优化建议**:

```python

# 调整连接池配?DB_POOL_SIZE=20

DB_MAX_OVERFLOW=40



# 优化查询索引

CREATE INDEX CONCURRENTLY idx_events_optimized 

ON classroom_events (class_id, timestamp DESC);

```



#### 3. 内存使用过高

**症状**: 系统内存不足，进程被 OOM Killer 终止



**解决方案**:

```bash

# 监控内存使用

free -h

ps aux --sort=-%mem | head



# 调整应用配置

WORKERS=1  # 减少工作进程?DB_POOL_SIZE=5  # 减少连接池大?```



#### 4. 测试失败

**症状**: `RuntimeError: There is no current event loop`



**解决方案**:

```bash

# 确保 pytest 配置正确

cat pytest.ini



# 检?conftest.py 配置

cat conftest.py



# 重新运行测试

pytest tests/ -v

```



### 日志分析



#### 查看应用日志

```bash

# 实时查看日志

tail -f /var/log/techerai/app.log



# 搜索错误日志

grep "ERROR" /var/log/techerai/app.log



# 分析特定时间段的日志

grep "2024-01-15T10:" /var/log/techerai/app.log

```



#### 日志级别说明

- **DEBUG**: 详细的调试信?- **INFO**: 一般信息记?- **WARNING**: 警告信息，需要关?- **ERROR**: 错误信息，需要处?- **CRITICAL**: 严重错误，系统可能无法继续运?

### 性能优化



#### 数据库优化
```sql
-- 更新统计信息
ANALYZE classroom_events;

-- 查询示例：按照班级与可见范围读取最新 100 条事件
EXPLAIN (ANALYZE, BUFFERS)
SELECT session_id, action_type, text, asr_confidence, created_at
FROM classroom_events
WHERE class_id = 'class-301'
  AND visibility_scope = 'teacher_only'
ORDER BY created_at DESC
LIMIT 100;

-- 推荐索引：按会话时间线与班级聚合加速查询
CREATE INDEX IF NOT EXISTS ix_classroom_events_session_created
    ON classroom_events (session_id, created_at DESC);
CREATE INDEX IF NOT EXISTS ix_classroom_events_class_visibility
    ON classroom_events (class_id, visibility_scope, created_at DESC);
CREATE INDEX IF NOT EXISTS ix_classroom_events_teacher_created
    ON classroom_events (teacher_id, created_at DESC);

-- 元数据键查询（需匹配实际使用的 metadata 字段）
CREATE INDEX IF NOT EXISTS ix_classroom_events_metadata
    ON classroom_events USING GIN (metadata);

-- 设置 Timescale 分片间隔（根据课堂长度与保留策略调整）
SELECT set_chunk_time_interval('classroom_events', INTERVAL '1 day');
```

```sql
-- 数据保留策略：示例为保留 90 天课堂事件
SELECT add_retention_policy('classroom_events', INTERVAL '90 days');

-- 启用压缩，按班级聚合、按时间排序
ALTER TABLE classroom_events
    SET (timescaledb.compress = true);
SELECT add_compression_policy(
    'classroom_events',
    INTERVAL '14 days'
);
ALTER TABLE classroom_events
    SET (
        timescaledb.compress_orderby = 'created_at DESC',
        timescaledb.compress_segmentby = 'class_id'
    );
```

> **注意**：生产环境应根据班级数量、事件写入速率和合规要求调整保留周期；执行保留/压缩策略前需确认备份与审计要求。

#### 应用优化

```python

# 使用连接?async with AsyncSessionLocal() as session:

    # 批量操作

    session.add_all(events)

    await session.commit()



# 异步处理

async def process_events_batch(events):

    tasks = [process_single_event(event) for event in events]

    await asyncio.gather(*tasks)

```



### 联系支持

如果遇到无法解决的问题，请提供以下信息：

- 错误日志和堆栈跟?- 系统环境信息

- 重现问题的步?- 相关配置文件



---



## 📝 更新日志



### v1.2.0 (2024-01-20)

- ?新增 `/events/latest` API端点

- ?增强请求验证和错误统?- ?扩展 Prometheus 监控指标

- ?更新 Grafana 仪表板配?- ?添加中文错误消息支持

- ?优化批量事件处理性能



### v1.1.0 (2024-01-18)

- ?添加事件摄取延迟监控

- ?实现请求验证错误统计

- ?优化数据库连接池配置

- ?增强日志结构化输?

### v1.0.0 (2024-01-15)

- ?初始版本发布

- ?基础事件处理功能

- ?TimescaleDB 集成

- ?Prometheus 监控

- ?完整测试覆盖



---



**© 2024 TecherAI Team. All rights reserved.**

