# אתר חומרי ההוראה של אדיאל

מאגר ציבורי, מוצג ב־GitHub Pages: https://adielkapah.github.io/teaching/ (ענף main, תיקיית השורש). כל push מתפרסם לבד תוך דקה־שתיים.

## מבנה
- `index.html` דף הבית, `assets/style.css` עיצוב משותף.
- תיקייה לכל תחום: `cs-foundations` (יסודות י–י"א), `cs-12` (י"ב), `web`, `data-science`, `math-371`, `training` (תיקייה לכל השתלמות/ערכה), `misc`.
- בכל תחום תיקייה לכל נושא, ובה `index.html` שמרכז את החומרים לפי שיעור.
- חומרי תלמיד בתיקיית הנושא; פתרונות ומחוונים ב־`solutions/`; מדריכים ותכנון ב־`teacher/`.
- שמות קבצים: `lesson-NN-<role>.html` (+ `.docx` להורדה), תפקידים: explain, worksheet, homework, slides, live-code, booklet, exam, review, solutions, guide, plan.
- מצגות: דף HTML עצמאי עם מציג (חצים, כל השקפים, הדפסה). קוד חי: תיקייה עם `index.html`, כפתורי העתקה והורדת זיפ עובדים מחוץ ל־claude.ai.

## הוספת חומר חדש
1. מכינים את החומר כקובץ Word (‎.docx, פסקאות קוד בסגנון Code) או כמצגת: תיקייה עם `slides/*.html` (כל קובץ `<section>` של 1920×1080, לפי סדר השמות) ו־`deck.css` אם יש.
2. מריצים משורש המאגר:
   - `python3 -I tools/add_material.py doc <file.docx> <תחום>/<נושא>/lesson-NN-<role> "<כותרת>"`
   - `python3 -I tools/add_material.py slides <deck-dir> <תחום>/<נושא>/lesson-NN-slides "<כותרת>"`
   הסקריפט כותב את דף ה־HTML עם פירורי הלחם, העיצוב ושורות ההתקנה כאפליקציה, ומעתיק את ה־Word להורדה. פתרונות ל־`solutions/`, חומר למורה ל־`teacher/`.
3. קוד חי: תיקייה `lesson-NN-live-code/index.html` באותו מבנה כמו הקיימות (כפתור הורדת זיפ עם גיבוי Blob, כפתור העתקה).
4. מוסיפים קישור ב־`index.html` של הנושא, בשורה של השיעור ובעמודה של סוג החומר, לפי סדר ההוראה. נושא חדש: תיקייה ממוספרת `NN-<מילת מפתח>` וכרטיס ב־`index.html` של התחום.
5. עדכון של חומר קיים (למשל מעבדת מבני נתונים ב־`cs-12/01-planning/data-structures-lab/`): משנים את הקובץ במקום, באותו נתיב.
6. commit ו־push ל־main, ובודקים שהדף עולה באתר.

חומר אישי או מידע על תלמידים מסוימים לא עולה לכאן, כי המאגר ציבורי.

`tools/` שומר את הסקריפטים שבנו את האתר מהייצוא של claude.ai (1.1.2027), לעיון.
