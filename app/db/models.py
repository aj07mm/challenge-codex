from sqlalchemy import Column, Integer, String, Text, ForeignKey, Boolean, DateTime, Float
from sqlalchemy.orm import relationship, declarative_base
import datetime

Base = declarative_base()

class Quiz(Base):
    __tablename__ = 'quizzes'
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    questions = relationship('Question', back_populates='quiz', cascade='all, delete-orphan')

class Question(Base):
    __tablename__ = 'questions'
    id = Column(Integer, primary_key=True, index=True)
    quiz_id = Column(Integer, ForeignKey('quizzes.id'), nullable=False)
    content = Column(Text, nullable=False)  # rich text content
    explanation = Column(Text, nullable=True)

    quiz = relationship('Quiz', back_populates='questions')
    options = relationship('Option', back_populates='question', cascade='all, delete-orphan')

class Option(Base):
    __tablename__ = 'options'
    id = Column(Integer, primary_key=True, index=True)
    question_id = Column(Integer, ForeignKey('questions.id'), nullable=False)
    content = Column(Text, nullable=False)  # rich text
    is_correct = Column(Boolean, default=False)

    question = relationship('Question', back_populates='options')

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)

    attempts = relationship('Attempt', back_populates='user')

class Attempt(Base):
    __tablename__ = 'attempts'
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    quiz_id = Column(Integer, ForeignKey('quizzes.id'), nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    score = Column(Integer, nullable=True)  # number of correct answers
    percentage = Column(Float, nullable=True)

    user = relationship('User', back_populates='attempts')
    quiz = relationship('Quiz')
    answers = relationship('Answer', back_populates='attempt', cascade='all, delete-orphan')
    notification = relationship('Notification', uselist=False, back_populates='attempt')

class Answer(Base):
    __tablename__ = 'answers'
    id = Column(Integer, primary_key=True, index=True)
    attempt_id = Column(Integer, ForeignKey('attempts.id'), nullable=False)
    question_id = Column(Integer, ForeignKey('questions.id'), nullable=False)
    selected_option_id = Column(Integer, ForeignKey('options.id'), nullable=True)
    is_correct = Column(Boolean, nullable=True)

    attempt = relationship('Attempt', back_populates='answers')
    question = relationship('Question')
    selected_option = relationship('Option')

class Notification(Base):
    __tablename__ = 'notifications'
    id = Column(Integer, primary_key=True, index=True)
    attempt_id = Column(Integer, ForeignKey('attempts.id'), nullable=False)
    status = Column(String(50), nullable=False, default='pending')  # pending, sent, failed
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    last_attempt = Column(DateTime, default=datetime.datetime.utcnow)

    attempt = relationship('Attempt', back_populates='notification')
