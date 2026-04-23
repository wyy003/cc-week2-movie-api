"""
数据库模型定义
4 张表：movies / actors / directors / ratings
关联表：movie_actor (多对多)
"""
from sqlalchemy import Column, Integer, String, Float, ForeignKey, Table, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker

Base = declarative_base()

# 多对多关联表：电影 ↔ 演员
movie_actor = Table(
    'movie_actor',
    Base.metadata,
    Column('movie_id', Integer, ForeignKey('movies.id'), primary_key=True),
    Column('actor_id', Integer, ForeignKey('actors.id'), primary_key=True)
)


class Movie(Base):
    """电影表"""
    __tablename__ = 'movies'

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    year = Column(Integer)
    director_id = Column(Integer, ForeignKey('directors.id'))

    # 关系
    director = relationship("Director", back_populates="movies")
    actors = relationship("Actor", secondary=movie_actor, back_populates="movies")
    ratings = relationship("Rating", back_populates="movie", cascade="all, delete-orphan")


class Actor(Base):
    """演员表"""
    __tablename__ = 'actors'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    birth_year = Column(Integer)

    # 关系
    movies = relationship("Movie", secondary=movie_actor, back_populates="actors")


class Director(Base):
    """导演表"""
    __tablename__ = 'directors'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    birth_year = Column(Integer)

    # 关系
    movies = relationship("Movie", back_populates="director")


class Rating(Base):
    """评分表（一对多：电影 ← 评分）"""
    __tablename__ = 'ratings'

    id = Column(Integer, primary_key=True, index=True)
    movie_id = Column(Integer, ForeignKey('movies.id'), nullable=False)
    user_name = Column(String, nullable=False)
    score = Column(Float, nullable=False)  # 0-10 分
    comment = Column(String)

    # 关系
    movie = relationship("Movie", back_populates="ratings")


# 数据库连接
SQLALCHEMY_DATABASE_URL = "sqlite:///./movies.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """初始化数据库"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
