import pytest
from app.api import get_performance_feedback
import asyncio

@pytest.mark.parametrize("percentage,expected", [
    (90, "Great job! You're excelling in this quiz!"),
    (75, "Good effort, keep practicing to improve!"),
    (50, "Keep learning and try again to improve your score!")
])
def test_performance_feedback(percentage, expected):
    assert get_performance_feedback(percentage) == expected

@pytest.mark.asyncio
async def test_send_email_notification():
    # Test the async mock email sends without error
    from app.api import send_email_notification
    await send_email_notification(
        user_name='Test User', user_email='test@example.com', quiz_title='Test Quiz',
        score=4, total=5, percentage=80.0, feedback='Great job!', timestamp=None
    )
    # If no exceptions, test passes
