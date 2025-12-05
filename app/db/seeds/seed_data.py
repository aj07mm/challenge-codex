from sqlalchemy.orm import Session
from app.db import models

def seed(db: Session):
    # Avoid reseeding if data exists
    if db.query(models.Quiz).first():
        print('Data already seeded')
        return

    # Quiz 1 - Agent Fundamentals
    quiz1 = models.Quiz(title='Agent Fundamentals', description='Basics of AI agent design')
    q1_1 = models.Question(content='What is an AI agent?', explanation='An AI agent interacts with the environment.')
    q1_1.options = [
        models.Option(content='A human expert', is_correct=False),
        models.Option(content='An autonomous entity perceiving environment', is_correct=True),
        models.Option(content='A physical robot only', is_correct=False),
        models.Option(content='A set of rules', is_correct=False),
    ]
    q1_2 = models.Question(content='Which component handles decision-making?', explanation='The agent program decides actions.')
    q1_2.options = [
        models.Option(content='Sensors', is_correct=False),
        models.Option(content='Actuators', is_correct=False),
        models.Option(content='Agent Program', is_correct=True),
        models.Option(content='Environment', is_correct=False),
    ]
    q1_3 = models.Question(content='What is the role of an environment in AI?', explanation='Environment defines what the agent interacts with.')
    q1_3.options = [
        models.Option(content='To learn from data', is_correct=False),
        models.Option(content='To provide data and context', is_correct=True),
        models.Option(content='To execute actions', is_correct=False),
        models.Option(content='To train the model', is_correct=False),
    ]
    q1_4 = models.Question(content='What is a reactive agent?', explanation='An agent that acts based on current percepts.')
    q1_4.options = [
        models.Option(content='Acts randomly', is_correct=False),
        models.Option(content='Has memory and plans ahead', is_correct=False),
        models.Option(content='Acts solely on current percepts', is_correct=True),
        models.Option(content='Is programmed to learn', is_correct=False),
    ]
    q1_5 = models.Question(content='What defines the performance measure?', explanation='Performance measure quantifies success.')
    q1_5.options = [
        models.Option(content='Input data', is_correct=False),
        models.Option(content='Agent behavior metric', is_correct=True),
        models.Option(content='Computing power', is_correct=False),
        models.Option(content='Sensor accuracy', is_correct=False),
    ]
    quiz1.questions = [q1_1, q1_2, q1_3, q1_4, q1_5]

    # Quiz 2 - Prompt Engineering
    quiz2 = models.Quiz(title='Prompt Engineering', description='Designing effective prompts for AI')
    q2_1 = models.Question(content='What is prompt engineering?', explanation='Creating inputs to guide AI outputs.')
    q2_1.options = [
        models.Option(content='Programming AI models directly', is_correct=False),
        models.Option(content='Designing input text for AI', is_correct=True),
        models.Option(content='Building hardware for AI', is_correct=False),
        models.Option(content='Training AI with data', is_correct=False),
    ]
    q2_2 = models.Question(content='Why is prompt clarity important?', explanation='Clear prompts yield better AI responses.')
    q2_2.options = [
        models.Option(content='AI ignores unclear prompts', is_correct=False),
        models.Option(content='Reduces confusion and errors', is_correct=True),
        models.Option(content='Makes AI faster', is_correct=False),
        models.Option(content='Increases training data', is_correct=False),
    ]
    q2_3 = models.Question(content='What does temperature parameter control?', explanation='Temperature affects output randomness.')
    q2_3.options = [
        models.Option(content='Speed of AI response', is_correct=False),
        models.Option(content='Creativity and randomness', is_correct=True),
        models.Option(content='Memory usage', is_correct=False),
        models.Option(content='Model size', is_correct=False),
    ]
    q2_4 = models.Question(content='When to use few-shot prompting?', explanation='Using examples to guide AI.')
    q2_4.options = [
        models.Option(content='When no examples are available', is_correct=False),
        models.Option(content='To provide example context', is_correct=True),
        models.Option(content='For debugging', is_correct=False),
        models.Option(content='To speed up training', is_correct=False),
    ]
    q2_5 = models.Question(content='What is zero-shot prompting?', explanation='Prompting without example context.')
    q2_5.options = [
        models.Option(content='Prompting with examples', is_correct=False),
        models.Option(content='Prompting without examples', is_correct=True),
        models.Option(content='Training AI without data', is_correct=False),
        models.Option(content='Using advanced AI only', is_correct=False),
    ]
    quiz2.questions = [q2_1, q2_2, q2_3, q2_4, q2_5]

    db.add_all([quiz1, quiz2])
    db.commit()
    print('Seed data inserted')
