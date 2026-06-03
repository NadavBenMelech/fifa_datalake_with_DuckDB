
<div dir="rtl">

# פרויקט Big Data – Data Lake עם DuckDB שלבים  ב+ג
מגישים:

אלעד נחום- 207201377

נדב בן מלך- 211728316

## כללי
בפרויקט זה נבנה Data Lake בפורמט Parquet באמצעות DuckDB, על בסיס נתוני RAW בפורמט JSON.
לאחר בניית המאגר, בוצע שלב חקר בסיסי (EDA) באמצעות שאילתות SQL בלבד, ללא שימוש ב-Pandas.

הפרויקט כולל:
- Data Lake מלא (לא מוגש)
- Data Lake מדגמי (מוגש)
- קוד פייתון ליצירת המאגרים
- קוד פייתון לשאילתות בסיסיות על המאגר
- README זה

---

## רשימת קבצים שהוגשו

- **part_B_create_full_datalake.py**  
  סקריפט פייתון ליצירת ה-Data Lake המלא. קורא נתוני RAW בפורמט JSON, מסנן משחקי FIFA World Cup בלבד, וממיר את הנתונים לקבצי Parquet עם חלוקה למחיצות לפי שנה וחודש.

- **part_B_create_sample_datalake.py**  
  סקריפט ליצירת Data Lake מדגמי מתוך המאגר המלא. בוחר דוגמית מאוזנת של נתונים ממספר שנים שונות, תוך שמירה על מבנה זהה לדאטה המלא.

- **part_C_basic_info.py**  
  סקריפט להרצת שאילתות SQL בסיסיות (EDA) על ה-Data Lake. מציג מידע כללי על המאגר: מספר שורות, סכמת עמודות, ערכי NULL, רשימת קבצי Parquet ופיזור הנתונים.

- **sample_datalake.ducklake/**  
  תיקיית ה-Data Lake המדגמי שהוגשה. מכילה קבצי Parquet בלבד, מחולקים למחיצות לפי שנה וחודש, עם אותן עמודות ומבנה כמו ה-Data Lake המלא.

- **README.md**  
  קובץ תיעוד הפרויקט. מתאר את מקור הנתונים, שלבי העבודה (ב׳ ו-ג׳), מבנה ה-Data Lake, אופן ההרצה ותוצאות השאילתות הבסיסיות.



---

## מקור הנתונים
הנתונים נלקחו ממאגר open-data-master, הכולל נתוני כדורגל בפורמט JSON:
- תיקיית `matches` – מידע כללי על משחקים
- תיקיית `events` – אירועים מפורטים מתוך המשחקים

בפרויקט זה נעשה שימוש **רק במשחקים מתחרויות FIFA World Cup**.

קישור:
https://github.com/statsbomb/open-data

---

## שלב ב – בניית Data Lake

### מטרה
המרת נתוני RAW (JSON) ל-Data Lake בפורמט Parquet, עם חלוקה למחיצות (Partitions) על פי זמן.

### קבצים
- part_B_create_full_datalake.py
- part_B_create_sample_datalake.py

### תהליך
1. קריאת קבצי `matches`
2. סינון משחקים לפי:
   - `competition_name = 'FIFA World Cup'`
3. חיבור קבצי `events` המתאימים למשחקים שנבחרו
4. שמירת הנתונים בפורמט Parquet
5. חלוקה למחיצות לפי:
   - `year_part`
   - `month_part`

### תוצרים
- **Data Lake מלא**  
  תיקייה:  
  `full_datalake.ducklake/`  
  כולל את כל הנתונים הרלוונטיים (34.4 MB)

- **Data Lake מדגמי**  
  תיקייה:  
  `sample_datalake.ducklake/`  
  כולל דוגמית קטנה עם:
  - אותן עמודות כמו בדאטה המלא
  - פיזור טוב של נתונים משלוש שנים שונות (1958, 1970, 2018)
  - גודל המתאים להגשה (3.44 MB)

### פיזור הדוגמית
בדוגמית נשמר פיזור מאוזן של אירועים:
- מספר שנים שונות
- סוגי אירועים מגוונים
- מספר משחקים שונים

בנוסף, הקוד מדפיס פלט שמאשר את הפיזור (כמות אירועים לכל שנה).

### אופן הרצה
 
קודם יש להריץ את  part_B_create_full_datalake.py ורק אז את part_B_create_sample_datalake.py


---

## שלב ג – מידע ראשוני בסיסי (EDA)

### מטרה
חקירה בסיסית של המאגר באמצעות **שאילתות SQL בלבד**, על גבי ה-Data Lake.

### קבצים
- part_C_basic_info.py


### אופן הרצה
- הקוד יכל לעבוד גם על הדאטה המלא וגם על הדוגמית
-  הבחירה נעשית באמצעות דגל אחד בקוד בשורה 20, על הבודקת לשנות לTRUE:
```python
USE_SAMPLE = True
```


## פלט הרצת שלב ג – part_C_basic_info.py

<div dir="ltr">

```text

[18:26:52] Connecting to Data Lake

[18:26:52] Total number of rows
total_rows: 524490

[18:26:52] Schema (columns and types)
num_columns: 47

┌──────────────────┬───────────────────────────────────────────────────┬─────────┬─────────┬─────────┬─────────┐
│ column_name      │ column_type                                       │ null    │ key     │ default │ extra   │
├──────────────────┼───────────────────────────────────────────────────┼─────────┼─────────┼─────────┼─────────┤
│ id               │ UUID                                              │ YES     │ NULL    │ NULL    │ NULL    │
│ index            │ BIGINT                                            │ YES     │ NULL    │ NULL    │ NULL    │
│ period           │ BIGINT                                            │ YES     │ NULL    │ NULL    │ NULL    │
│ timestamp        │ TIME                                              │ YES     │ NULL    │ NULL    │ NULL    │
│ minute           │ BIGINT                                            │ YES     │ NULL    │ NULL    │ NULL    │
│ second           │ BIGINT                                            │ YES     │ NULL    │ NULL    │ NULL    │
│ type             │ STRUCT(id BIGINT, "name" VARCHAR)                 │ YES     │ NULL    │ NULL    │ NULL    │
│ possession       │ BIGINT                                            │ YES     │ NULL    │ NULL    │ NULL    │
│ possession_team  │ STRUCT(id BIGINT, "name" VARCHAR)                 │ YES     │ NULL    │ NULL    │ NULL    │
│ play_pattern     │ STRUCT(id BIGINT, "name" VARCHAR)                 │ YES     │ NULL    │ NULL    │ NULL    │
│ ...              │ ...                                               │ ...     │ ...     │ ...     │ ...     │
│ miscontrol       │ STRUCT(aerial_won BOOLEAN)                        │ YES     │ NULL    │ NULL    │ NULL    │
│ 50_50            │ STRUCT(outcome STRUCT(id BIGINT, "name" VARCHAR)) │ YES     │ NULL    │ NULL    │ NULL    │
│ half_start       │ STRUCT(late_video_start BOOLEAN)                  │ YES     │ NULL    │ NULL    │ NULL    │
│ player_off       │ STRUCT(permanent BOOLEAN)                         │ YES     │ NULL    │ NULL    │ NULL    │
│ filename         │ VARCHAR                                           │ YES     │ NULL    │ NULL    │ NULL    │
│ competition_name │ VARCHAR                                           │ YES     │ NULL    │ NULL    │ NULL    │
│ season_name      │ VARCHAR                                           │ YES     │ NULL    │ NULL    │ NULL    │
│ match_date       │ DATE                                              │ YES     │ NULL    │ NULL    │ NULL    │
│ month_part       │ BIGINT                                            │ YES     │ NULL    │ NULL    │ NULL    │
│ year_part        │ BIGINT                                            │ YES     │ NULL    │ NULL    │ NULL    │
└──────────────────┴───────────────────────────────────────────────────┴─────────┴─────────┴─────────┴─────────┘

[18:26:52] Sample rows (10)
(10 שורות לדוגמה הוצגו בהצלחה)

[18:26:52] NULL count per column
nulls[duration]: 163674
nulls[tactics]: 523816
nulls[related_events]: 23444
nulls[player]: 4635
nulls[position]: 4635
nulls[location]: 6304
nulls[pass]: 376756
nulls[carry]: 406499
nulls[ball_receipt]: 506030
nulls[under_pressure]: 421476
nulls[clearance]: 520782
nulls[shot]: 520586
nulls[goalkeeper]: 519876
nulls[off_camera]: 520566
nulls[counterpress]: 510170
nulls[duel]: 515683
nulls[interception]: 521486
nulls[out]: 522139
nulls[foul_won]: 522859
nulls[dribble]: 519532
nulls[block]: 524172
nulls[foul_committed]: 523388
nulls[ball_recovery]: 523301
nulls[substitution]: 523477
nulls[injury_stoppage]: 524384
nulls[bad_behaviour]: 524390
nulls[miscontrol]: 524409
nulls[50_50]: 524030
nulls[half_start]: 524484
nulls[player_off]: 524489

[18:26:53] Number of Parquet files in the Data Lake
parquet_files_count: 11

[18:26:53] List of Parquet files (relative paths)
year_part=1958/month_part=6
year_part=1962/month_part=5
year_part=1970/month_part=6
year_part=1974/month_part=6
year_part=1974/month_part=7
year_part=1986/month_part=6
year_part=1990/month_part=6
year_part=2018/month_part=6
year_part=2018/month_part=7
year_part=2022/month_part=11
year_part=2022/month_part=12

[18:26:53] Events per year (distribution check)
1958: 7341
1962: 3754
1970: 20029
1974: 19259
1986: 8466
1990: 3140
2018: 227849
2022: 234652

[18:26:53] Most common event types (top 10)
Pass: 147734
Ball Receipt*: 137775
Carry: 117991
Pressure: 45213
Ball Recovery: 13701
Duel: 8807
Clearance: 5631
Block: 5198
Dribble: 4958
Goal Keeper: 4614

[18:26:53] Done – Part C completed successfully


```
</div>


## מידע כללי על הדאטה (Data Overview)

ה־Data Lake שנבנה בפרויקט מבוסס על נתוני אירועים מפורטים ממשחקי **FIFA World Cup**,  
ומאוחסן בפורמט **Parquet** עם חלוקה למחיצות (Partitions) לפי זמן.

---

### היקף הנתונים
- מספר רשומות (שורות): **524,490**
- מספר עמודות: **47**
- כל שורה מייצגת **אירוע בודד** שהתרחש במהלך משחק

---

### מבנה העמודות

#### עמודות מזהים וזמן
- `id` – מזהה ייחודי לאירוע  
- `index` – אינדקס האירוע בתוך המשחק  
- `period` – מחצית המשחק  
- `timestamp`, `minute`, `second` – זמן מדויק של האירוע  

#### עמודות תיאור אירוע
- `type` – סוג האירוע (Pass, Shot, Duel וכו’)  
- `play_pattern` – דפוס המשחק  
- `possession`, `possession_team` – מידע על החזקת הכדור  

#### שחקנים וקבוצות
- `player` – השחקן המעורב  
- `position` – מיקום השחקן  
- `team` – הקבוצה  

#### עמודות ייעודיות לאירועים
- `pass`, `shot`, `carry`, `duel`, `dribble`, `clearance`, `goalkeeper` ועוד  
- עמודות אלו מאוכלסות רק כאשר סוג האירוע רלוונטי

#### מטא־דאטה
- `competition_name` – שם התחרות  
- `season_name` – עונת המשחקים  
- `match_date` – תאריך המשחק  
- `filename` – קובץ המקור של האירוע  

#### עמודות חלוקה למחיצות
- `year_part` – שנת המשחק  
- `month_part` – חודש המשחק  

---

### ערכים חסרים (NULLs)
- עמודות מזהים, זמן ותחרות אינן מכילות ערכי NULL  
- עמודות אירוע ייעודיות מכילות ערכי NULL רבים –  
  תופעה צפויה במבנה נתונים מבוסס אירועים

---

### מבנה האחסון
- הנתונים מאוחסנים כקבצי **Parquet**
- חלוקה למחיצות לפי:
  - `year_part`
  - `month_part`
- מבנה זה מאפשר שאילתות יעילות וסריקה ממוקדת לפי זמן

---

### סיכום
ה־Data Lake מייצג מאגר אירועים רחב, עשיר ומפורט,  
ומאפשר ניתוח אנליטי מתקדם של משחקי גביע העולם בקנה מידה גדול,  
תוך שמירה על מבנה יעיל, אחיד וניתן להרחבה.


</div>
