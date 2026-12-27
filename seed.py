"""ממלא את מסד הנתונים בנתוני דוגמה: צוות שמארגן אירועים ופעילויות.

שימי לב: הקובץ מוחק את כל מה שיש בטבלאות ומתחיל מחדש.
"""
import asyncio
from datetime import datetime, timedelta

from sqlalchemy import delete

from app.database import Base, SessionLocal, engine
from app.models import Comment, Project, Task, User
from app.security import hash_password

PASSWORD = "Test1234"

# שם משתמשת, תפקיד
USERS = [
    ("michal", "admin"),
    ("ruti", "developer"),
    ("sara", "developer"),
    ("lea", "developer"),
    ("dina", "viewer"),
]

# שם הפרויקט, תיאור
PROJECTS = [
    ("אירוע סוף שנה", "ערב חגיגי לכל הצוות והמשפחות"),
    ("טיול שנתי", "יום טיול בצפון"),
    ("שיפוץ המשרד", "צביעה, ריהוט וסידור מחדש"),
]

# מספר הפרויקט, כותרת, תיאור, עדיפות, מצב, אחראית, נוצרה לפני כמה ימים, שעות עד הסגירה
TASKS = [
    (0, "להזמין אולם", "אולם ל-100 אורחים", "high", "closed", "ruti", 12, 30),
    (0, "לשלוח הזמנות", "לשלוח במייל לכל המשפחות", "high", "closed", "sara", 11, 52),
    (0, "להזמין אוכל", "כולל מנות צמחוניות", "high", "done", "ruti", 7, None),
    (0, "להכין מצגת", "תמונות מכל השנה", "medium", "in_progress", "lea", 5, None),
    (0, "לקנות פרחים", "סידור לכל שולחן", "low", "open", None, 3, None),
    (1, "להזמין אוטובוס", "אוטובוס ל-50 נוסעים", "high", "closed", "sara", 10, 44),
    (1, "לבחור מסלול", "מסלול קל שמתאים לכולם", "medium", "closed", "lea", 9, 26),
    (1, "להכין רשימת משתתפים", "שמות ומספרי טלפון", "medium", "in_progress", "sara", 4, None),
    (1, "לקנות כיבוד", "שתייה וחטיפים לדרך", "medium", "open", None, 2, None),
    (2, "לבחור צבע לקירות", "להביא שלוש דוגמאות", "high", "closed", "ruti", 8, 18),
    (2, "לקנות שולחנות", "חמישה שולחנות עבודה", "medium", "in_progress", "ruti", 3, None),
    (2, "לסדר את הארון", "למיין ולזרוק מה שלא צריך", "low", "open", None, 1, None),
]

# מספר המשימה, מי כתבה, ההערה
COMMENTS = [
    (2, "ruti", "האוכל הוזמן, מוכן לאישור"),
    (3, "lea", "מחכה לעוד תמונות"),
    (7, "sara", "חסרים עדיין שלושה מספרי טלפון"),
    (10, "ruti", "מצאתי שולחנות במחיר טוב"),
]


async def seed() -> None:
    now = datetime.now()

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async with SessionLocal() as session:
        # מוחקים לפי הסדר: קודם את מי שמצביעה על אחרות
        for table in (Comment, Task, Project, User):
            await session.execute(delete(table))

        users = {
            name: User(username=name, hashed_password=hash_password(PASSWORD), role=role)
            for name, role in USERS
        }
        projects = [Project(name=name, description=text) for name, text in PROJECTS]
        session.add_all([*users.values(), *projects])
        await session.flush()  # שולח למסד כדי לקבל את המספרים

        tasks = []
        for project, title, text, priority, status, assignee, days_ago, hours in TASKS:
            created = now - timedelta(days=days_ago)
            tasks.append(
                Task(
                    title=title,
                    description=text,
                    priority=priority,
                    status=status,
                    created_at=created,
                    closed_at=created + timedelta(hours=hours) if hours else None,
                    due_date=(created + timedelta(days=14)).date(),
                    project_id=projects[project].id,
                    assignee_id=users[assignee].id if assignee else None,
                )
            )
        session.add_all(tasks)
        await session.flush()

        session.add_all(
            Comment(content=text, task_id=tasks[task].id, author_id=users[author].id)
            for task, author, text in COMMENTS
        )
        await session.commit()

    await engine.dispose()
    print(f"Done: {len(USERS)} users, {len(PROJECTS)} projects, {len(TASKS)} tasks, {len(COMMENTS)} comments")


if __name__ == "__main__":
    asyncio.run(seed())
