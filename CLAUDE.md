# אתר חומרי ההוראה של אדיאל

מאגר ציבורי, מוצג ב־GitHub Pages: https://adielkapah.github.io/teaching/ (ענף main, תיקיית השורש). כל push מתפרסם לבד תוך דקה־שתיים.

## מבנה
- `index.html` דף הבית, `assets/style.css` עיצוב משותף.
- תיקייה לכל תחום: `cs-foundations` (יסודות י–י"א), `cs-12` (י"ב), `web`, `data-science`, `math-371`, `training` (תיקייה לכל השתלמות/ערכה), `misc`.
- בכל תחום תיקייה לכל נושא, ובה `index.html` שמרכז את החומרים לפי שיעור.
- חומרי תלמיד בתיקיית הנושא; פתרונות ומחוונים ב־`solutions/`; מדריכים ותכנון ב־`teacher/`.
- שמות קבצים: `lesson-NN-<role>.html` (+ `.docx` להורדה), תפקידים: explain, worksheet, homework, slides, live-code, booklet, exam, review, solutions, guide, plan.
- מצגות: דף HTML עצמאי עם מציג (חצים, כל השקפים, הדפסה). קוד חי: תיקייה עם `index.html`, כפתורי העתקה והורדת זיפ עובדים מחוץ ל־claude.ai.

## מבחנים ופתרונות שלהם: רק בדרייב
- מבחן, בוחן, חצי בחינה, סימולציה, והפתרונות והמחוונים שלהם, לא עולים לאתר הציבורי. הם נשמרים רק בתיקייה הפרטית בדרייב "מבחנים ופתרונות", בתת־תיקייה של התחום, ושם רק לאדיאל יש גישה.
- באתר, במקום המבחן, שורה אחת: "🔒 המבחן והפתרון ב-Drive (למורה בלבד)" עם קישור לתת־התיקייה.
- מבחן בתוך מסמך אחר (מצגת, מדריך, מסמך חומרים): מוציאים רק את חלק המבחן והפתרון שלו, גם מקובץ ה־Word, ושמים שם את אותה שורה.
- דפי עבודה, שיעורי בית, דפי חזרה ודפי תבניות נשארים באתר עם הפתרונות שלהם.
- בתוך כל תחום יש תת־תיקייה לכל נושא, באותו סדר ובאותו מספור כמו באתר. הקישור הנעול באתר מוביל לתיקיית הנושא של המבחן, לא לתיקייה הכללית.
- י"ב (cs-12): 06 שרשרת חוליות https://drive.google.com/drive/folders/1QMJ927AWpmEyPIgqKhJnwyPI9fXbjkLh · 07 עצים בינאריים https://drive.google.com/drive/folders/1hSXus6Thawgue_txfQtyPJa6AQQn3jTj · 08 OOP א' https://drive.google.com/drive/folders/1zFza8OAlZcUwpARIa2jVrISt62SOP_tG · 09 OOP ב' https://drive.google.com/drive/folders/115JeBJhNTdj5mF3X1176QLAjFUUckNdR · 10 OOP ג' https://drive.google.com/drive/folders/1FCbEtN0eppyfkRrWPVGTUZh7J95mKHyO · 11 תקופת בגרויות https://drive.google.com/drive/folders/15vGIDPrPbStddpeLGNhjdM-7y6u-hcRW · 12 חזרה – מבחנים מסכמים https://drive.google.com/drive/folders/1ogyTDZf9B0mutCSHIy73yt_3lE4ZmMAy
- יסודות (cs-foundations): 06 יחידה 3 – תנאים https://drive.google.com/drive/folders/1xAXuX5uUe9GHNq3he0RIWvo6rQvtgsW5 · 11 יחידה 8 – מחרוזות https://drive.google.com/drive/folders/1t6uHU-uG48t1wdV2Uh3n2LRySHMmbNCu · 15 חזרה לבגרות https://drive.google.com/drive/folders/1-1QrP3YtcwSRl9RbD0eWKkT3cTvD7vJT · 16 מבחנים לפי שלבים https://drive.google.com/drive/folders/1BbIzaRKFwNn8POnDtyXcfB_gTXBQn7Jq
- בנושאים שיש בהם כמה מבחנים שלמים (תקופת בגרויות, חזרה, חזרה לבגרות, מבחנים לפי שלבים) יש בתוך תיקיית הנושא תיקייה לכל מבחן, עם הפתרון והמחוון שלו. הקישור הנעול באתר מוביל לתיקייה של אותו מבחן.
- נושא חדש: פותחים בדרייב תת־תיקייה חדשה בתחום, עם המספור של הנושא באתר.
- בינתיים הכלל חל על יסודות ועל י"ב בלבד. המבחנים של מדעי הנתונים ושל ההשתלמויות עדיין באתר, עד שאדיאל יחליט.

## הוספת חומר חדש
1. מכינים את החומר כקובץ Word (‎.docx, פסקאות קוד בסגנון Code) או כמצגת: תיקייה עם `slides/*.html` (כל קובץ `<section>` של 1920×1080, לפי סדר השמות) ו־`deck.css` אם יש.
2. מריצים משורש המאגר:
   - `python3 -I tools/add_material.py doc <file.docx> <תחום>/<נושא>/lesson-NN-<role> "<כותרת>"`
   - `python3 -I tools/add_material.py slides <deck-dir> <תחום>/<נושא>/lesson-NN-slides "<כותרת>"`
   הסקריפט כותב את דף ה־HTML עם פירורי הלחם, העיצוב ושורות ההתקנה כאפליקציה, ומעתיק את ה־Word להורדה. פתרונות ל־`solutions/`, חומר למורה ל־`teacher/`.
3. קוד חי: תיקייה `lesson-NN-live-code/index.html` באותו מבנה כמו הקיימות (כפתור הורדת זיפ עם גיבוי Blob, כפתור העתקה).
   חובה לכל מי שעובד במאגר, גם Claude וגם דואט: אחרי כל קוד חי חדש או ששונה מריצים משורש המאגר `python3 -I tools/build_lab.py`, ומעלים באותו commit את הקבצים שהשתנו. הסקריפט מכניס את הקוד למעבדת מבני הנתונים ובונה מחדש את המעבדה לתלמידים. תיקייה חדשה של קוד חי: מוסיפים לה שורה ב־`MAP` שבראש הסקריפט, כדי שתיכנס ללשונית הנכונה.
4. מוסיפים קישור ב־`index.html` של הנושא, בשורה של השיעור ובעמודה של סוג החומר, לפי סדר ההוראה. נושא חדש: תיקייה ממוספרת `NN-<מילת מפתח>` וכרטיס ב־`index.html` של התחום.
5. עדכון של חומר קיים (למשל מעבדת מבני נתונים ב־`cs-12/01-planning/data-structures-lab/`): משנים את הקובץ במקום, באותו נתיב.
   המעבדה לתלמידים: `lab/index.html` נבנה מהמעבדה של המורה, ולכן לא עורכים אותו ביד. גם אחרי שינוי במעבדה עצמה מריצים `tools/build_lab.py`. `lab/lessons.json` הוא רשימת השיעורים שאדיאל פתח לתלמידים: לא מוסיפים לה ולא מוחקים ממנה בלי שהוא ביקש.
   Claude, כשיש לו גישה לארטיפקטים של אדיאל, מעדכן אחרי ה־push גם את הגרסה ב־claude.ai: https://claude.ai/artifact/7zr2at8jndf8uZWzGmir5u (אותו ארטיפקט, לא חדש). מעלים את `cs-12/01-planning/data-structures-lab/index.html` בלי שורת ה־`<link rel="manifest"`. מי שאין לו גישה כותב לאדיאל שהגרסה שם עוד לא עודכנה.
6. commit ו־push ל־main, ובודקים שהדף עולה באתר.

חומר אישי או מידע על תלמידים מסוימים לא עולה לכאן, כי המאגר ציבורי.

`tools/` שומר את הסקריפטים שבנו את האתר מהייצוא של claude.ai (1.1.2027), לעיון.
