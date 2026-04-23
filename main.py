"""
FastAPI 电影库 API
包含 3 个关联查询：
1. GET /actors/{id}/movies - 演员的所有电影
2. GET /movies/{id} - 电影详情（包含演员+导演）
3. GET /movies?min_rating=8.0 - 平均分≥指定值的电影
"""
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
import models
import schemas

app = FastAPI(title="电影库 API", version="2.0")

# 初始化数据库
models.init_db()


@app.get("/")
def root():
    return {"message": "电影库 API v2.0 - FastAPI + Pydantic + SQLAlchemy"}


# ==================== Movies ====================

@app.post("/movies", response_model=schemas.Movie, status_code=201)
def create_movie(movie: schemas.MovieCreate, db: Session = Depends(models.get_db)):
    """创建电影"""
    db_movie = models.Movie(
        title=movie.title,
        year=movie.year,
        director_id=movie.director_id
    )

    # 添加演员（多对多关系）
    if movie.actor_ids:
        actors = db.query(models.Actor).filter(models.Actor.id.in_(movie.actor_ids)).all()
        db_movie.actors = actors

    db.add(db_movie)
    db.commit()
    db.refresh(db_movie)
    return db_movie


@app.get("/movies", response_model=List[schemas.Movie])
def list_movies(
    min_rating: Optional[float] = Query(None, ge=0, le=10, description="最低平均评分"),
    db: Session = Depends(models.get_db)
):
    """
    列出所有电影
    关联查询 3: 如果指定 min_rating，返回平均分≥该值的电影
    """
    if min_rating is not None:
        # 关联查询：计算每部电影的平均分，筛选≥min_rating的
        subquery = db.query(
            models.Rating.movie_id,
            func.avg(models.Rating.score).label('avg_score')
        ).group_by(models.Rating.movie_id).subquery()

        movies = db.query(models.Movie).join(
            subquery, models.Movie.id == subquery.c.movie_id
        ).filter(subquery.c.avg_score >= min_rating).all()
    else:
        movies = db.query(models.Movie).all()

    return movies


@app.get("/movies/{movie_id}", response_model=schemas.MovieDetail)
def get_movie(movie_id: int, db: Session = Depends(models.get_db)):
    """
    获取电影详情
    关联查询 2: 返回电影 + 演员 + 导演 + 评分
    """
    movie = db.query(models.Movie).filter(models.Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="电影不存在")

    # 计算平均分
    avg_rating = db.query(func.avg(models.Rating.score)).filter(
        models.Rating.movie_id == movie_id
    ).scalar()

    # 构造响应
    movie_dict = {
        "id": movie.id,
        "title": movie.title,
        "year": movie.year,
        "director_id": movie.director_id,
        "director": movie.director,
        "actors": movie.actors,
        "ratings": movie.ratings,
        "average_rating": round(avg_rating, 2) if avg_rating else None
    }

    return movie_dict


@app.delete("/movies/{movie_id}", status_code=204)
def delete_movie(movie_id: int, db: Session = Depends(models.get_db)):
    """删除电影"""
    movie = db.query(models.Movie).filter(models.Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="电影不存在")

    db.delete(movie)
    db.commit()
    return None


# ==================== Actors ====================

@app.post("/actors", response_model=schemas.Actor, status_code=201)
def create_actor(actor: schemas.ActorCreate, db: Session = Depends(models.get_db)):
    """创建演员"""
    db_actor = models.Actor(**actor.model_dump())
    db.add(db_actor)
    db.commit()
    db.refresh(db_actor)
    return db_actor


@app.get("/actors", response_model=List[schemas.Actor])
def list_actors(db: Session = Depends(models.get_db)):
    """列出所有演员"""
    return db.query(models.Actor).all()


@app.get("/actors/{actor_id}/movies", response_model=schemas.ActorWithMovies)
def get_actor_movies(actor_id: int, db: Session = Depends(models.get_db)):
    """
    获取演员的所有电影
    关联查询 1: 演员 → 电影（多对多）
    """
    actor = db.query(models.Actor).filter(models.Actor.id == actor_id).first()
    if not actor:
        raise HTTPException(status_code=404, detail="演员不存在")

    return actor


# ==================== Directors ====================

@app.post("/directors", response_model=schemas.Director, status_code=201)
def create_director(director: schemas.DirectorCreate, db: Session = Depends(models.get_db)):
    """创建导演"""
    db_director = models.Director(**director.model_dump())
    db.add(db_director)
    db.commit()
    db.refresh(db_director)
    return db_director


@app.get("/directors", response_model=List[schemas.Director])
def list_directors(db: Session = Depends(models.get_db)):
    """列出所有导演"""
    return db.query(models.Director).all()


# ==================== Ratings ====================

@app.post("/ratings", response_model=schemas.Rating, status_code=201)
def create_rating(rating: schemas.RatingCreate, db: Session = Depends(models.get_db)):
    """创建评分"""
    # 检查电影是否存在
    movie = db.query(models.Movie).filter(models.Movie.id == rating.movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="电影不存在")

    db_rating = models.Rating(**rating.model_dump())
    db.add(db_rating)
    db.commit()
    db.refresh(db_rating)
    return db_rating


@app.get("/ratings", response_model=List[schemas.Rating])
def list_ratings(movie_id: Optional[int] = None, db: Session = Depends(models.get_db)):
    """列出评分（可按电影筛选）"""
    query = db.query(models.Rating)
    if movie_id:
        query = query.filter(models.Rating.movie_id == movie_id)
    return query.all()
