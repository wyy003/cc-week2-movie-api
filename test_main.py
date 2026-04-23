"""
测试文件 - 用业务话命名测试
要求：≥8 条测试，覆盖率 ≥50%
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import app
from models import Base, get_db

# 测试数据库
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    """每个测试前重建数据库"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_user_can_create_director():
    """用户能创建导演"""
    response = client.post("/directors", json={"name": "诺兰", "birth_year": 1970})
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "诺兰"
    assert data["id"] is not None


def test_user_can_create_actor():
    """用户能创建演员"""
    response = client.post("/actors", json={"name": "莱昂纳多", "birth_year": 1974})
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "莱昂纳多"


def test_user_can_create_movie_with_director_and_actors():
    """用户能创建电影并关联导演和演员"""
    # 先创建导演和演员
    director_resp = client.post("/directors", json={"name": "诺兰", "birth_year": 1970})
    director_id = director_resp.json()["id"]

    actor_resp = client.post("/actors", json={"name": "莱昂纳多", "birth_year": 1974})
    actor_id = actor_resp.json()["id"]

    # 创建电影
    response = client.post("/movies", json={
        "title": "盗梦空间",
        "year": 2010,
        "director_id": director_id,
        "actor_ids": [actor_id]
    })
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "盗梦空间"
    assert data["director_id"] == director_id


def test_user_can_get_movie_with_actors_and_director():
    """用户能获取电影详情（包含演员和导演）"""
    # 准备数据
    director_resp = client.post("/directors", json={"name": "诺兰"})
    director_id = director_resp.json()["id"]

    actor_resp = client.post("/actors", json={"name": "莱昂纳多"})
    actor_id = actor_resp.json()["id"]

    movie_resp = client.post("/movies", json={
        "title": "盗梦空间",
        "year": 2010,
        "director_id": director_id,
        "actor_ids": [actor_id]
    })
    movie_id = movie_resp.json()["id"]

    # 获取详情
    response = client.get(f"/movies/{movie_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "盗梦空间"
    assert data["director"]["name"] == "诺兰"
    assert len(data["actors"]) == 1
    assert data["actors"][0]["name"] == "莱昂纳多"


def test_user_can_see_all_movies_of_an_actor():
    """用户能查看演员的所有电影"""
    # 准备数据
    actor_resp = client.post("/actors", json={"name": "莱昂纳多"})
    actor_id = actor_resp.json()["id"]

    client.post("/movies", json={"title": "盗梦空间", "actor_ids": [actor_id]})
    client.post("/movies", json={"title": "泰坦尼克号", "actor_ids": [actor_id]})

    # 查询演员的电影
    response = client.get(f"/actors/{actor_id}/movies")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "莱昂纳多"
    assert len(data["movies"]) == 2
    movie_titles = [m["title"] for m in data["movies"]]
    assert "盗梦空间" in movie_titles
    assert "泰坦尼克号" in movie_titles


def test_user_can_rate_a_movie():
    """用户能给电影评分"""
    # 先创建电影
    movie_resp = client.post("/movies", json={"title": "盗梦空间", "year": 2010})
    movie_id = movie_resp.json()["id"]

    # 评分
    response = client.post("/ratings", json={
        "movie_id": movie_id,
        "user_name": "张三",
        "score": 9.5,
        "comment": "非常好看"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["score"] == 9.5
    assert data["user_name"] == "张三"


def test_user_can_see_average_rating_in_movie_detail():
    """用户能在电影详情中看到平均评分"""
    # 创建电影
    movie_resp = client.post("/movies", json={"title": "盗梦空间"})
    movie_id = movie_resp.json()["id"]

    # 添加多个评分
    client.post("/ratings", json={"movie_id": movie_id, "user_name": "张三", "score": 9.0})
    client.post("/ratings", json={"movie_id": movie_id, "user_name": "李四", "score": 8.0})

    # 获取详情
    response = client.get(f"/movies/{movie_id}")
    data = response.json()
    assert data["average_rating"] == 8.5


def test_user_can_filter_movies_by_minimum_rating():
    """用户能筛选平均分≥指定值的电影"""
    # 创建两部电影
    movie1_resp = client.post("/movies", json={"title": "高分电影"})
    movie1_id = movie1_resp.json()["id"]

    movie2_resp = client.post("/movies", json={"title": "低分电影"})
    movie2_id = movie2_resp.json()["id"]

    # 评分
    client.post("/ratings", json={"movie_id": movie1_id, "user_name": "用户1", "score": 9.0})
    client.post("/ratings", json={"movie_id": movie1_id, "user_name": "用户2", "score": 9.0})

    client.post("/ratings", json={"movie_id": movie2_id, "user_name": "用户3", "score": 5.0})

    # 筛选平均分≥8.0的电影
    response = client.get("/movies?min_rating=8.0")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "高分电影"


def test_user_should_not_rate_nonexistent_movie():
    """用户不能给不存在的电影评分"""
    response = client.post("/ratings", json={
        "movie_id": 99999,
        "user_name": "张三",
        "score": 9.0
    })
    assert response.status_code == 404


def test_user_can_delete_movie():
    """用户能删除电影"""
    movie_resp = client.post("/movies", json={"title": "待删除电影"})
    movie_id = movie_resp.json()["id"]

    response = client.delete(f"/movies/{movie_id}")
    assert response.status_code == 204

    # 验证已删除
    get_resp = client.get(f"/movies/{movie_id}")
    assert get_resp.status_code == 404
