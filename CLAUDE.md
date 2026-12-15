# MONEY MIND – אתר הסיכומים הציבורי

אתר סטטי ב-GitHub Pages: https://elad6996.github.io/moneymind/
כל סיכום שוק של אלעד (ELAD YAKOV) עולה לכאן כעמוד ציבורי שנפתח בכל דפדפן, בלי Claude ובלי הרשמה.
המאגר נפרד לחלוטין מיומן המסחר הפרטי (-trading-journal). אין לשים כאן שום מידע אישי, עסקאות, פוזיציות או נתוני היומן.

## איך מפרסמים סיכום (כל משימה מתוזמנת עושה את זה בסוף)

1. שמרו את ה-HTML הסופי של הסיכום (אותו קובץ שפורסם כארטיפקט) ואת ה-PDF, אם יש, לקבצים בתיקיית עבודה.
2. הריצו:
   ```
   python3 tools/publish.py --type <morning|pre-open|update|weekly-review|weekly-prep|special> \
     --date YYYY-MM-DD [--time HH:MM] --title "כותרת" --summary "שורת תקציר אחת, עד ~140 תווים" \
     --html /path/index.html [--pdf /path/file.pdf]
   ```
   - `--date` הוא תאריך המסחר/הסיכום, `--time` בשעון ישראל.
   - בלי `--pdf` הסקריפט מפיק PDF מהעמוד בעצמו.
   - `--summary` מופיע בתצוגה המקדימה בוואטסאפ ובדף הבית: משפט אחד, עובדתי, בלי המלצות.
3. `git add -A && git commit -m "publish: <id>" && git -c push.negotiate=true push`
4. הלינקים: `https://elad6996.github.io/moneymind/b/<id>/` (הסקריפט מדפיס אותם). GitHub Pages מתעדכן תוך דקה–שתיים.

## מה הסקריפט עושה
- מסיר מהעמוד דברים שעובדים רק בתוך Claude (כפתורי רענון, סקריפטים של window.claude, לינקים ל-claude.ai).
- מחליף את Google Fonts בגופנים שמאוחסנים באתר (assets/fonts – Rubik + Heebo בלבד, אף פעם לא גופן serif/כתב יד).
- מסיר את הלוגו המצויר של העמוד – באתר יש לוגו אחד בלבד: הלוגו המקורי (assets/logo.png) עם השם ELAD YAKOV בפס העליון.
- מוסיף בסוף כל סיכום הבהרה קבועה: שום דבר אינו המלצה לפעולה ואינו ייעוץ השקעות.
- מוסיף תגיות og לתצוגה מקדימה, ומפיק PDF מהעמוד הציבורי (עם אותו מיתוג והבהרה).
- מייצר og.jpg ממותג, מעדכן את data/briefings.json, את דף הבית (index.html) ואת הלינקים הקבועים:
  - `/latest/` – הסיכום האחרון מכל סוג
  - `/latest/morning/`, `/latest/pre-open/`, `/latest/update/`, `/latest/weekly-review/`, `/latest/weekly-prep/`, `/latest/special/`

## כללים
- אל תערכו ידנית את index.html או latest/ – הם נבנים מחדש (`python3 tools/publish.py --rebuild`).
- עיצוב: עברית RTL, Rubik לכותרות + Heebo לטקסט, טקסט גוף ~17px, שום טקסט מתחת ל-15px בטלפון.
- תוכן ציבורי בלבד: סקירות שוק. בלי המלצות קנייה/מכירה.
