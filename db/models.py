from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum as SqlEnum,
    Float,
    ForeignKey,
    Integer,
    JSON,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB

from db.database import Base, engine
from schemas.user import AuthProvider

try:
     conn = engine.connect()
     print("Database Connected Successfully")
     conn.close()
except Exception as e:
     print(e)

class User(Base):
     __tablename__ = "users"

     id = Column(Integer, primary_key=True,index=True)
     name = Column(String(100),nullable=False)
     email = Column(String(255),unique=True,nullable=False)
     password_hash = Column(Text,nullable=False)
     role= Column(String(20),default="teacher")
     auth_provider = Column(SqlEnum(AuthProvider),nullable=True,default=AuthProvider.email)
     provider_id = Column(String(255),nullable=True,unique=True)
     profile_picture = Column(String,nullable=True)
     created_at = Column(DateTime(timezone=True),server_default=func.now())
     total_evaluations = Column(Integer,default=0)

class EvaluationSession(Base):
     __tablename__ = "evaluation_sessions"

     id = Column(Integer,primary_key=True)
     created_at = Column(DateTime(timezone=True),server_default=func.now())
     user_id = Column(Integer,ForeignKey("users.id",ondelete="CASCADE"),nullable=False)
     session_name = Column(String,nullable=False)
     model_paper_filename = Column(String,nullable=False)
     model_paper = Column(Integer,nullable=False)
     total_student = Column(Integer,nullable=True)
     saved_at=Column(Integer,nullable=True)
     
class ModelPaper(Base):
     __tablename__ = "model_papers"
     id = Column(Integer,primary_key=True)
     session_id = Column(Integer,ForeignKey("evaluation_sessions.id",ondelete='CASCADE'),nullable=False)
     paper_name = Column(String(150),nullable=False)
     model_docx_path = Column(String,nullable=False)
     max_marks = Column(Float,nullable=False)
     created_at = Column(DateTime(timezone=True),server_default=func.now())
     total_student = Column(Integer,nullable=False)
     updated_at = Column(DateTime(timezone=True),server_default=func.now())
class ModelQuestion(Base):
     __tablename__ = "model_questions"

     id  = Column(Integer,primary_key=True)
     model_id = Column(Integer,ForeignKey("model_papers.id",ondelete="CASCADE"),nullable=False)
     question_number = Column(Integer,nullable=False)
     question_text= Column(Text,nullable=False)
     model_answer= Column(Text,nullable=False)
     max_marks = Column(Numeric(5,2),nullable=False)
class StudentResult(Base):
     __tablename__ = "student_results"

     id  = Column(Integer,primary_key=True,index=True)
     session_id = Column(Integer,ForeignKey("evaluation_sessions.id",ondelete='CASCADE'),nullable=False)
     model_id = Column(Integer,ForeignKey("model_papers.id" ,ondelete='CASCADE'),nullable=False)
     total_marks = Column(Numeric(5,2),nullable=False)
     # max_marks = Column(float,nullable=False)
     evaluation_json = Column(JSONB,nullable=False)
     processed_at = Column(DateTime(timezone=True),server_default=func.now())
     file_path = Column(Text,nullable=False)
     