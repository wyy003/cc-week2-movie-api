"""
Pydantic schemas - 用于 API 请求/响应的数据验证
这是 W2 的核心训练点：把业务需求转换为结构化 schema
"""
from pydantic import BaseModel, Field
from typing import List, Optional


# Actor schemas
class ActorBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    birth_year: Optional[int] = Field(None, ge=1800, le=2100)


class ActorCreate(ActorBase):
    pass


class Actor(ActorBase):
    id: int

    class Config:
        from_attributes = True


# Director schemas
class DirectorBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    birth_year: Optional[int] = Field(None, ge=1800, le=2100)


class DirectorCreate(DirectorBase):
    pass


class Director(DirectorBase):
    id: int

    class Config:
        from_attributes = True


# Rating schemas
class RatingBase(BaseModel):
    user_name: str = Field(..., min_length=1, max_length=50)
    score: float = Field(..., ge=0, le=10)
    comment: Optional[str] = Field(None, max_length=500)


class RatingCreate(RatingBase):
    movie_id: int


class Rating(RatingBase):
    id: int
    movie_id: int

    class Config:
        from_attributes = True


# Movie schemas
class MovieBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    year: Optional[int] = Field(None, ge=1800, le=2100)
    director_id: Optional[int] = None


class MovieCreate(MovieBase):
    actor_ids: List[int] = []


class Movie(MovieBase):
    id: int

    class Config:
        from_attributes = True


class MovieDetail(Movie):
    """电影详情（包含导演和演员）"""
    director: Optional[Director] = None
    actors: List[Actor] = []
    ratings: List[Rating] = []
    average_rating: Optional[float] = None

    class Config:
        from_attributes = True


# Actor with movies
class ActorWithMovies(Actor):
    """演员及其参演的所有电影"""
    movies: List[Movie] = []

    class Config:
        from_attributes = True
