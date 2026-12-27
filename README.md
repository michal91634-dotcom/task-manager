<div dir="rtl">

# לוח המשימות

מערכת לניהול משימות של צוות: מנהלת יוצרת פרויקטים ומשימות, העובדות לוקחות ומסיימות אותן, והמנהלת מאשרת.

## הרשאות

| תפקיד | מה מותר |
|---|---|
| admin | ניהול פרויקטים, משימות ומשתמשות, אישור סופי למשימה |
| developer | לקיחת משימה, סיום והוספת הערות |
| viewer | צפייה בלבד |

## טכנולוגיות

FastAPI, SQL Server, SQLAlchemy, Pydantic, JWT, bcrypt, pytest, pandas, HTML, CSS, JavaScript

## מבנה

- `app/routers` – קבלת הבקשות
- `app/services` – הלוגיקה
- `app/repositories` – הגישה למסד הנתונים
- `client` – האתר
- `tests` – טסטים
- `analysis.ipynb` – ניתוח נתונים

## הפעלה

1. יוצרים מסד נתונים ריק בשם `TaskManager` ב-`(localdb)\MSSQLLocalDB`. נדרש ODBC Driver 17.
2. מתקינים את הספריות: `pip install -r requirements.txt`
3. יוצרים קובץ `.env` ובו שורה אחת: `SECRET_KEY=` ואחריה טקסט אקראי של 32 תווים לפחות
4. ממלאים נתוני דוגמה: `python seed.py`
5. מפעילים: `uvicorn app.main:app --reload`
6. נכנסים ל-http://127.0.0.1:8000/site/

משתמשות לדוגמה: `michal` (מנהלת), `ruti` (מפתחת), `dina` (צופה). הסיסמה של כולן: `Test1234`

הרצת הטסטים: `python -m pytest`

</div>
