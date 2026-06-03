import streamlit as st
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os


# ============================================================
# configuration and layout
# ============================================================
DB_PATH = os.path.join(os.path.dirname(__file__), "fifa_worldcup_gold.db")
st.set_page_config(page_title="World Cup Analytics", page_icon="⚽", layout="wide")

def init_feedback_table():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS user_feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            analysis_name TEXT,
            feedback_text TEXT
        )
    """)
    conn.commit()
    conn.close()

init_feedback_table()

# css: hebrew text (rtl), charts and tables (ltr)
st.markdown("""
<style>
    .stApp { direction: rtl; }
    h1, h2, h3, p, div { text-align: right; }

    section[data-testid="stSidebar"] {
        direction: ltr;
        text-align: left;
        min-width: 260px;
        max-width: 260px;
    }

    .stDataFrame, .stTable { direction: ltr; }
    div[data-testid="stMarkdownContainer"] p { direction: rtl; }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data(table_name):
    try:
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
        conn.close()
        return df
    except Exception:
        return pd.DataFrame()


# ============================================================
# main title
# ============================================================
st.title("⚽ נתוני מונדיאל")
st.markdown("""
ברוכים הבאים לדאשבורד הפרויקט.
מערכת זו מציגה תובנות עומק המבוססות על נתוני **StatsBomb**, תוך שימוש במדדים מתקדמים והתמקדות בטורנירי מונדיאל בלבד 
וזאת על מנת לחשוף את הסיפורים שהתוצאה הסופית מסתירה.
""")
st.markdown("---")

# ============================================================
# sidebar navigation (simplified)
# ============================================================
analysis = st.sidebar.radio(
    "Select analysis:",
    [
        "Underdog Wins",
        "Shot Strategy",
        "xG Performance",
        "Long Range Goals",
        "Conversion Rate",
        "Aggressive Matches",
        "User Feedback"

    ]
)
# ============================================================
# Feedback
# ============================================================
st.sidebar.markdown("---")
st.sidebar.markdown("### 📝 פידבק והערות")

feedback_text = st.sidebar.text_area(
    "הערה / תובנה מהדאשבורד:",
    placeholder="כתוב כאן תובנות, שאלות או הערות..."
)

if st.sidebar.button("💾 שמור פידבק"):
    if feedback_text.strip():
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO user_feedback (timestamp, analysis_name, feedback_text)
            VALUES (?, ?, ?)
        """, (
            pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S"),
            analysis,
            feedback_text
        ))
        conn.commit()
        conn.close()
        st.sidebar.success("הפידבק נשמר ✔️")
    else:
        st.sidebar.warning("לא ניתן לשמור פידבק ריק")


st.sidebar.markdown("---")
st.sidebar.info("Data Source: StatsBomb | Engine: DuckDB & SQLite")



# ============================================================
# dashboard content
# ============================================================

# --- 1. Underdog Wins ---
# analysis: identifies matches where teams outperformed their xG,
# indicating statistically unlikely victories
if analysis == "Underdog Wins":
    st.header("💸 השוד הגדול (ניצחונות מפתיעים)")
    st.write("""
    ניתוח זה מזהה משחקים שבהם קבוצה ניצחה בניגוד לכל הסיכויים הסטטיסטיים.
    אנו משווים את השערים בפועל למדד ה-xG (שערים צפויים). פער גדול מעיד על ניצחון שהושג בזכות מזל רב או חוסר יעילות קיצוני של הקבוצה היריבה.
    """)

    df = load_data("underdog_wins")
    if not df.empty:
        st.dataframe(
            df.style.background_gradient(subset=['luck_factor'], cmap="Reds"),
            use_container_width=True
        )

# --- 2. Shot Strategy ---
# analysis: evaluates team decision-making by comparing average
# shot distance to average shot quality (xG)
elif analysis == "Shot Strategy":
    st.header("🧠 האסטרטגים (אינטליגנציית בעיטה)")

    # 1) intro text: how to read + what is avg xG
    st.markdown("""
    ### איך לקרוא את הגרף?
    - **ציר X**: מרחק בעיטה ממוצע (יותר שמאלה = בעיטות קרובות יותר).
    
    - **ציר avg xG per shot :Y** = איכות מצב ממוצעת לבעיטה.

    **מה זה avg xG?**  
    xG (Expected Goals) הוא מדד שמעריך את ההסתברות שבעיטה תהפוך לשער (למשל 0.20 ≈ 20%).  
    לכן **avg xG per shot** אומר: *בממוצע, מה איכות המצבים שהנבחרת יצרה בכל בעיטה*.  
    נבחרת עם avg xG גבוה לא בהכרח בועטת הרבה — אבל כשהיא בועטת, זה בדרך כלל ממצב טוב.
    """)

    df = load_data("shot_strategy")
    if not df.empty:
        df_base = df.copy()

        # 2) graph first (interactive highlight will depend on filters below,
        # but we show the chart first as "overview" to keep the story order)
        fig, ax = plt.subplots(figsize=(10, 6))

        sns.scatterplot(
            data=df_base,
            x="avg_shot_distance",
            y="avg_xg_per_shot",
            s=160,
            ax=ax,
            color="lightgray",
            edgecolor=None
        )

        ax.set_title("Shot Strategy: Distance vs Average Shot Quality")
        ax.set_xlabel("Average Shot Distance (Yards)")
        ax.set_ylabel("Average xG per Shot")
        chart_slot = st.pyplot(fig)

        # 3) short text about controls impact
        st.markdown("""
        הבחירות למטה משפיעות על **הטבלה** וגם על **הדגשה בגרף**:
        - סינון יציבות (Shots): מסיר נבחרות עם מעט בעיטות כדי לא להסיק מסקנות ממדגם קטן.
        - סינון איכות (avg xG): משאיר רק נבחרות שהמצבים הממוצעים שלהן איכותיים מספיק.
        """)

        # 4) two controls in one row (half/half)
        shots_min = int(df_base["total_shots"].min())
        shots_max = int(df_base["total_shots"].max())

        step = 10
        shots_cap = 230

        upper = min(shots_max, shots_cap)

        if shots_min >= upper:
            shot_options = [shots_min]
        else:
            shot_options = sorted(set(
                [shots_min] +
                list(range(((shots_min + step - 1) // step) * step, upper + 1, step)) +
                [upper]
            ))

        col1, col2 = st.columns(2)

        with col1:
            min_shots = st.selectbox(
                "Minimum number of shots (stability filter):",
                options=shot_options,
                index=shot_options.index(30) if 30 in shot_options else 0
            )

        df_filtered = df_base[df_base["total_shots"] >= int(min_shots)].copy()

        # keep the xG control stable and clean (0.10–0.25)
        xg_options = [round(x, 2) for x in
                      [0,0.10, 0.11, 0.12, 0.13, 0.14, 0.15, 0.16, 0.17,
                       0.18, 0.19, 0.20, 0.21, 0.22]]

        with col2:
            min_avg_xg = st.selectbox(
                "Minimum avg xG per shot (quality filter):",
                options=xg_options,
                index=xg_options.index(0.12) if 0.12 in xg_options else 0
            )

        df_selected = df_filtered[df_filtered["avg_xg_per_shot"] >= float(min_avg_xg)].copy()

        # update chart with highlight (this is the interactive part)
        fig2, ax2 = plt.subplots(figsize=(10, 6))

        sns.scatterplot(
            data=df_filtered,
            x="avg_shot_distance",
            y="avg_xg_per_shot",
            s=160,
            ax=ax2,
            color="lightgray",
            edgecolor=None
        )

        if not df_selected.empty:
            sns.scatterplot(
                data=df_selected,
                x="avg_shot_distance",
                y="avg_xg_per_shot",
                s=240,
                ax=ax2,
                color="tab:blue",
                edgecolor=None
            )

            for _, row in df_selected.iterrows():
                ax2.text(
                    row["avg_shot_distance"] + 0.15,
                    row["avg_xg_per_shot"],
                    f'{row["team_name"]} ({int(row["total_shots"])})',
                    fontsize=8
                )

        ax2.set_title("Shot Strategy: Highlighted by Filters")
        ax2.set_xlabel("Average Shot Distance (Yards)")
        ax2.set_ylabel("Average xG per Shot")

        # replace the chart (so user sees change immediately)
        chart_slot.pyplot(fig2)

        # 5) table last
        df_selected = df_selected.sort_values(
            by=["avg_xg_per_shot", "total_shots"],
            ascending=[False, False]
        ).reset_index(drop=True)

        st.dataframe(
            df_selected[["team_name", "total_shots", "avg_xg_per_shot", "avg_shot_distance"]],
            use_container_width=True
        )


# --- 3. xG Performance ---
# analysis:
# shows players who scored more goals than expected (xG).
# a single slider controls how extreme the overperformance is.
elif analysis == "xG Performance":
    st.header("🎯 הצלפים (יכולת סיום מול צפי)")

    st.markdown("""
    **Performance Delta** = שערים בפועל − שערים צפויים (xG)

    הסליידר מאפשר לבחור כמה חריג צריך להיות הפער
    כדי להיחשב “סיומת יוצאת דופן”.
    """)

    df = load_data("player_xg_performance")
    if not df.empty:

        # single slider: minimum overperformance
        min_delta = st.slider(
            "פער מינימלי מעל xG:",
            min_value=float(df["performance_delta"].min()),
            max_value=float(df["performance_delta"].max()),
            value=0.0,
            step=0.1
        )

        df_filtered = df[df["performance_delta"] >= min_delta] \
            .sort_values("performance_delta", ascending=False)

        fig, ax = plt.subplots(figsize=(10, 6))

        sns.barplot(
            data=df_filtered.head(15),
            x="performance_delta",
            y="player_name",
            ax=ax,
            palette="magma"
        )

        ax.axvline(0, color="gray", linestyle="--")
        ax.set_title("Top Finishers: Goals vs Expected Goals")
        ax.set_xlabel("Goals − xG")
        ax.set_ylabel("Player")

        st.pyplot(fig)

        st.dataframe(
            df_filtered[
                [
                    "player_name",
                    "team_name",
                    "actual_goals",
                    "expected_goals",
                    "performance_delta"
                ]
            ].reset_index(drop=True),
            use_container_width=True
        )

# --- 4. Long Range Goals ---
# analysis: ranks goals scored from the longest distances
elif analysis == "Long Range Goals":
    st.header("🚀 הטילים (שערים מרחוק)")
    st.write("""
    שערים נדירים שנכבשו ממרחק רב.
    ניתוח זה מדגיש ביצועים יוצאי דופן מחוץ לרחבה, בהם הסיכוי להבקיע נמוך במיוחד.
    """)

    df = load_data("long_range_goals")
    if not df.empty:
        fig, ax = plt.subplots(figsize=(10, 5))
        sns.barplot(
            data=df,
            x='shot_distance_yards',
            y='player_name',
            hue='team_name',
            dodge=False,
            ax=ax,
            palette="coolwarm"
        )
        ax.set_title("Longest Distance Goals")
        st.pyplot(fig)

# --- 5. Conversion Rate ---
# analysis: measures team efficiency by calculating the percentage
# of shots converted into goals
elif analysis == "Conversion Rate":
    st.header("⚡ יעילות הקבוצה")
    st.write("""
    יחס ההמרה מציג כמה מהבעיטות של הנבחרת הפכו לשערים.
    בטורניר קצר, יעילות גבוהה חשובה יותר מכמות מצבים.
    """)

    df = load_data("team_efficiency")
    if not df.empty:
        fig, ax = plt.subplots(figsize=(10, 5))
        sns.barplot(
            data=df,
            x='team_name',
            y='conversion_rate_pct',
            palette="viridis",
            ax=ax
        )
        plt.xticks(rotation=45)
        ax.set_title("Team Conversion Rate (%)")
        st.pyplot(fig)

# --- 6. Aggressive Matches ---
# analysis: ranks matches by foul count using SQL window functions
elif analysis == "Aggressive Matches":
    st.header("🥊 זירת קרב (דירוג אלימות)")
    st.write("""
    ניתוח המשחקים האגרסיביים ביותר לפי מספר העבירות.
    שימוש בפונקציית RANK מאפשר לזהות משחקים שבהם הלחץ והמתח הגיעו לשיא.
    """)

    df = load_data("aggressive_matches")
    if not df.empty:
        st.table(df)


# --- User Feedback ---
# analysis: displays user feedback stored in SQLite
# using expanders for a clean, readable layout
elif analysis == "User Feedback":
    st.header("📝 פידבק משתמשים")

    conn = sqlite3.connect(DB_PATH)
    df_feedback = pd.read_sql_query(
        """
        SELECT id, timestamp, analysis_name, feedback_text
        FROM user_feedback
        ORDER BY timestamp DESC
        """,
        conn
    )
    conn.close()

    if df_feedback.empty:
        st.info("עדיין לא נכתבו פידבקים.")
    else:
        for _, row in df_feedback.iterrows():
            with st.expander(
                f"🕒 {row['timestamp']} | ניתוח: {row['analysis_name']}",
                expanded=False
            ):
                st.write(row["feedback_text"])

                col1, col2 = st.columns([8, 1])
                with col2:
                    if st.button("🗑️ מחק", key=f"delete_{row['id']}"):
                        conn = sqlite3.connect(DB_PATH)
                        cur = conn.cursor()
                        cur.execute(
                            "DELETE FROM user_feedback WHERE id = ?",
                            (int(row["id"]),)
                        )
                        conn.commit()
                        conn.close()
                        st.success("ההערה נמחקה")
                        st.rerun()
