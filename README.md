# Week 2 - 电影库 API (FastAPI 版本)

按照培养方案 v3 要求重做的电影库项目。

## 技术栈

- **FastAPI** - 现代 Python Web 框架
- **Pydantic** - 数据验证和 schema 定义
- **SQLAlchemy** - ORM 数据库操作
- **Pytest** - 测试框架

## 数据库设计（4 张表）

### 1. movies（电影表）
- id, title, year, director_id

### 2. actors（演员表）
- id, name, birth_year

### 3. directors（导演表）
- id, name, birth_year

### 4. ratings（评分表）
- id, movie_id, user_name, score, comment

### 关联表
- movie_actor（多对多：电影 ↔ 演员）

## 业务关系

- **多对多**：电影 ↔ 演员（一部电影有多个演员，一个演员演过多部电影）
- **多对一**：电影 → 导演（一部电影有一个导演，一个导演导过多部电影）
- **一对多**：电影 ← 评分（一部电影有多个评分）

## 3 个关联查询 API

### 1. 获取演员的所有电影
```bash
GET /actors/{actor_id}/movies
```
业务含义：查看某个演员参演过的所有电影

### 2. 获取电影详情（包含演员+导演+评分）
```bash
GET /movies/{movie_id}
```
业务含义：查看一部电影的完整信息，包括导演是谁、有哪些演员、平均评分多少

### 3. 筛选高分电影
```bash
GET /movies?min_rating=8.0
```
业务含义：找出平均评分≥8.0的所有电影

## 安装和运行

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 启动服务
```bash
uvicorn main:app --reload
```

服务将运行在 http://localhost:8000

### 3. 查看 API 文档
打开浏览器访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 测试

### 运行所有测试
```bash
pytest test_main.py -v
```

### 查看覆盖率
```bash
pytest test_main.py --cov=. --cov-report=html
```

覆盖率报告会生成在 `htmlcov/index.html`

## 测试说明（10 条，用业务话命名）

1. `test_user_can_create_director` - 用户能创建导演
2. `test_user_can_create_actor` - 用户能创建演员
3. `test_user_can_create_movie_with_director_and_actors` - 用户能创建电影并关联导演和演员
4. `test_user_can_get_movie_with_actors_and_director` - 用户能获取电影详情（包含演员和导演）
5. `test_user_can_see_all_movies_of_an_actor` - 用户能查看演员的所有电影
6. `test_user_can_rate_a_movie` - 用户能给电影评分
7. `test_user_can_see_average_rating_in_movie_detail` - 用户能在电影详情中看到平均评分
8. `test_user_can_filter_movies_by_minimum_rating` - 用户能筛选平均分≥指定值的电影
9. `test_user_should_not_rate_nonexistent_movie` - 用户不能给不存在的电影评分
10. `test_user_can_delete_movie` - 用户能删除电影

每个测试名都是一句完整的业务场景描述，不需要读代码就能理解在测什么。

## API 使用示例

### 创建导演
```bash
curl -X POST http://localhost:8000/directors \
  -H "Content-Type: application/json" \
  -d '{"name": "诺兰", "birth_year": 1970}'
```

### 创建演员
```bash
curl -X POST http://localhost:8000/actors \
  -H "Content-Type: application/json" \
  -d '{"name": "莱昂纳多", "birth_year": 1974}'
```

### 创建电影（关联导演和演员）
```bash
curl -X POST http://localhost:8000/movies \
  -H "Content-Type: application/json" \
  -d '{"title": "盗梦空间", "year": 2010, "director_id": 1, "actor_ids": [1]}'
```

### 给电影评分
```bash
curl -X POST http://localhost:8000/ratings \
  -H "Content-Type: application/json" \
  -d '{"movie_id": 1, "user_name": "张三", "score": 9.5, "comment": "非常好看"}'
```

### 查看演员的所有电影
```bash
curl http://localhost:8000/actors/1/movies
```

### 查看电影详情
```bash
curl http://localhost:8000/movies/1
```

### 筛选高分电影
```bash
curl http://localhost:8000/movies?min_rating=8.0
```

## 与 W2 原版的对比

| 项目 | 原版 (flask-movie-api) | 重做版 (本项目) |
|------|----------------------|----------------|
| 框架 | Flask | FastAPI ✅ |
| 数据验证 | 手写 JSON 校验 | Pydantic ✅ |
| ORM | sqlite3 原生 | SQLAlchemy ✅ |
| 表数量 | 2 张 | 4 张 ✅ |
| 关联查询 | 0 个 | 3 个 ✅ |
| 测试 | 0 条 | 10 条 ✅ |
| 覆盖率 | 0% | ≥50% ✅ |

## 学到了什么

1. **Pydantic 的作用**：把业务需求转换为结构化 schema，自动验证数据
2. **SQLAlchemy 的关系**：多对多、多对一、一对多在代码里怎么表达
3. **关联查询**：如何用 ORM 写"演员的所有电影"、"电影的平均分"这种跨表查询
4. **测试驱动**：用业务话命名测试，让不读代码的人也能理解系统在做什么
5. **FastAPI 的优势**：自动生成 API 文档、类型检查、异步支持

## 符合 W2 验收标准

- ✅ W2-CK1：8 个 curl 命令都能跑（包括 3 个关联查询）
- ✅ W2-CK2：能在纸上画出 4 张表的业务关系图
- ✅ W2-CK3：10 条测试，覆盖率 ≥50%，测试名用业务话
