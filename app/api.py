from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db import models
from pydantic import BaseModel, EmailStr
from typing import List, Optional
import datetime

router = APIRouter()

# Existing output schemas here (omitted for brevity)
class OptionOut(BaseModel):
    id: int
    content: str

    class Config:
        orm_mode = True

class QuestionOut(BaseModel):
    id: int
    content: str
    options: List[OptionOut]

    class Config:
        orm_mode = True

class QuizOut(BaseModel):
    id: int
    title: str
    description: Optional[str]

    class Config:
        orm_mode = True

class QuizDetailOut(QuizOut):
    questions: List[QuestionOut]

# New schemas for creating quiz and attempt
class QuizCreate(BaseModel):
    title: str
    description: Optional[str]

    class Config:
        orm_mode = True

class OptionIn(BaseModel):
    content: str
    is_correct: bool

class QuestionIn(BaseModel):
    content: str
    explanation: Optional[str]
    options: List[OptionIn]

class QuizFullCreate(QuizCreate):
    questions: List[QuestionIn]

# User input and output schemas
class UserIn(BaseModel):
    name: str
    email: EmailStr

class AttemptStartOut(BaseModel):
    attempt_id: int
    quiz_id: int
    quiz_title: str
    timestamp: datetime.datetime
    questions: List[QuestionOut]

    class Config:
        orm_mode = True

# Answer submission input
class AnswerIn(BaseModel):
    question_id: int
    selected_option_id: Optional[int]

class AttemptSubmitIn(BaseModel):
    user: UserIn
    answers: List[AnswerIn]

# Performance feedback helper

def get_performance_feedback(percentage: float) -> str:
    if percentage >= 80:
        return "Great job! You're excelling in this quiz!"
    elif percentage >= 60:
        return "Good effort, keep practicing to improve!"
    else:
        return "Keep learning and try again to improve your score!"

# Mock async email notification
async def send_email_notification(user_name: str, user_email: str, quiz_title: str, score: int, total: int, percentage: float, feedback: str, timestamp: datetime.datetime):
    # Simulate async email sending delay
    import asyncio
    await asyncio.sleep(1)
    print(f"[Email sent] To: {user_email} | {user_name} | Quiz: {quiz_title} | Score: {score}/{total} ({percentage:.2f}%)")

# Trigger background notification and update Notification record
from fastapi import BackgroundTasks
from sqlalchemy.orm import Session

def trigger_notification_background(attempt_id: int, db: Session, background_tasks: BackgroundTasks):
    attempt = db.query(models.Attempt).filter(models.Attempt.id == attempt_id).first()
    if not attempt:
        return

    # Prepare email info
    user = attempt.user
    quiz = attempt.quiz
    score = attempt.score
    total = len(quiz.questions)
    percentage = attempt.percentage
    feedback = get_performance_feedback(percentage)
    timestamp = attempt.timestamp

    async def notify():
        try:
            await send_email_notification(user.name, user.email, quiz.title, score, total, percentage, feedback, timestamp)
            # Update notification status
            notification = attempt.notification
            if notification:
                notification.status = 'sent'
                notification.last_attempt = datetime.datetime.utcnow()
                db.commit()
        except Exception as ex:
            notification = attempt.notification
            if notification:
                notification.status = 'failed'
                notification.last_attempt = datetime.datetime.utcnow()
                db.commit()

    background_tasks.add_task(notify)

# Quiz Management
@router.get('/quizzes', response_model=List[QuizOut])
def get_quizzes(db: Session = Depends(get_db)):
    quizzes = db.query(models.Quiz).all()
    return quizzes

@router.get('/quizzes/{quiz_id}', response_model=QuizDetailOut)
def get_quiz(quiz_id: int, db: Session = Depends(get_db)):
    quiz = db.query(models.Quiz).filter(models.Quiz.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail='Quiz not found')
    for q in quiz.questions:
        for opt in q.options:
            setattr(opt, 'is_correct', None)  # Hide correct answer
    return quiz

@router.post('/quizzes', response_model=QuizOut)
def create_quiz(quiz_in: QuizFullCreate, db: Session = Depends(get_db)):
    quiz = models.Quiz(title=quiz_in.title, description=quiz_in.description)
    for q in quiz_in.questions:
        question = models.Question(content=q.content, explanation=q.explanation)
        for o in q.options:
            option = models.Option(content=o.content, is_correct=o.is_correct)
            question.options.append(option)
        quiz.questions.append(question)
    db.add(quiz)
    db.commit()
    db.refresh(quiz)
    return quiz

# Quiz Attempt & Submission
@router.post('/attempts/start', response_model=AttemptStartOut)
def start_attempt(user_in: UserIn, quiz_id: int, db: Session = Depends(get_db)):
    quiz = db.query(models.Quiz).filter(models.Quiz.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail='Quiz not found')

    user = db.query(models.User).filter(models.User.email == user_in.email).first()
    if not user:
        user = models.User(name=user_in.name, email=user_in.email)
        db.add(user)
        db.commit()
        db.refresh(user)

    attempt = models.Attempt(user_id=user.id, quiz_id=quiz.id, timestamp=datetime.datetime.utcnow())
    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    questions_out = []
    for q in quiz.questions:
        questions_out.append(models.Question(id=q.id, content=q.content, options=q.options))

    return AttemptStartOut(
        attempt_id=attempt.id,
        quiz_id=quiz.id,
        quiz_title=quiz.title,
        timestamp=attempt.timestamp,
        questions=questions_out
    )

@router.post('/attempts/{attempt_id}/submit')
def submit_attempt(attempt_id: int, attempt_in: AttemptSubmitIn, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    attempt = db.query(models.Attempt).filter(models.Attempt.id == attempt_id).first()
    if not attempt:
        raise HTTPException(status_code=404, detail='Attempt not found')

    if attempt.score is not None:
        raise HTTPException(status_code=400, detail='Attempt already submitted')

    # Ensure user matches
    if attempt.user.email != attempt_in.user.email:
        raise HTTPException(status_code=400, detail='User email does not match attempt user')

    # Process answers
    correct_count = 0
    total_questions = len(attempt.quiz.questions)
    for ans_in in attempt_in.answers:
        question = db.query(models.Question).filter(models.Question.id == ans_in.question_id).first()
        if not question:
            continue
        selected_option = None
        if ans_in.selected_option_id:
            selected_option = db.query(models.Option).filter(models.Option.id == ans_in.selected_option_id).first()

        is_correct = selected_option.is_correct if selected_option else False
        if is_correct:
            correct_count += 1

        answer = models.Answer(
            attempt_id=attempt.id,
            question_id=question.id,
            selected_option_id=selected_option.id if selected_option else None,
            is_correct=is_correct
        )
        db.add(answer)

    attempt.score = correct_count
    attempt.percentage = (correct_count / total_questions) * 100

    # Add or update notification record
    notification = attempt.notification
    if not notification:
        notification = models.Notification(attempt_id=attempt.id, status='pending', timestamp=datetime.datetime.utcnow(), last_attempt=datetime.datetime.utcnow())
        db.add(notification)
    else:
        notification.status = 'pending'
        notification.last_attempt = datetime.datetime.utcnow()

    db.commit()

    # Trigger async email notification
    trigger_notification_background(attempt.id, db, background_tasks)

    # Build per-question feedback
    feedbacks = []
    for ans in attempt.answers:
        q = ans.question
        feedbacks.append({
            'question_id': q.id,
            'correct': ans.is_correct,
            'explanation': q.explanation
        })

    response = {
        'score': attempt.score,
        'percentage': attempt.percentage,
        'performance_feedback': get_performance_feedback(attempt.percentage),
        'question_feedback': feedbacks
    }

    return response

# User Progress endpoints
from fastapi.responses import JSONResponse

@router.get('/users/{user_id}/attempts')
def get_user_attempts(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail='User not found')
    attempts = db.query(models.Attempt).filter(models.Attempt.user_id == user.id).all()
    result = []
    for att in attempts:
        result.append({
            'attempt_id': att.id,
            'quiz_id': att.quiz_id,
            'quiz_title': att.quiz.title,
            'timestamp': att.timestamp,
            'score': att.score,
            'percentage': att.percentage
        })
    return result

@router.get('/attempts/{attempt_id}')
def get_attempt_details(attempt_id: int, db: Session = Depends(get_db)):
    attempt = db.query(models.Attempt).filter(models.Attempt.id == attempt_id).first()
    if not attempt:
        raise HTTPException(status_code=404, detail='Attempt not found')

    answer_breakdown = []
    for ans in attempt.answers:
        answer_breakdown.append({
            'question_id': ans.question.id,
            'question': ans.question.content,
            'selected_option': ans.selected_option.content if ans.selected_option else None,
            'correct': ans.is_correct,
            'explanation': ans.question.explanation
        })

    response = {
        'attempt_id': attempt.id,
        'user_id': attempt.user_id,
        'quiz_id': attempt.quiz_id,
        'quiz_title': attempt.quiz.title,
        'timestamp': attempt.timestamp,
        'score': attempt.score,
        'percentage': attempt.percentage,
        'answers': answer_breakdown
    }
    return response

@router.get('/users/{user_id}/stats')
def get_user_stats(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail='User not found')

    attempts = db.query(models.Attempt).filter(models.Attempt.user_id == user.id).all()
    total_attempts = len(attempts)
    avg_score = sum(att.percentage or 0 for att in attempts) / total_attempts if total_attempts > 0 else 0

    return {
        'total_attempts': total_attempts,
        'average_score': avg_score
    }
