"""
NEET PG Study Companion

This Streamlit app delivers an Instagram-style study feed and a Duolingo-inspired
progress dashboard. Students swipe through high-yield items one at a time—videos,
questions, and notes—while earning XP, badges, and maintaining streaks.
"""

from __future__ import annotations

from datetime import date
from typing import Dict, List

import streamlit as st

# ---------------------------
# Data and initial state
# ---------------------------

CONTENT_FEED: List[Dict] = [
    {
        "type": "video",
        "title": "Rapid ECG Interpretation (5 min)",
        "topic": "Cardiology",
        "video_url": "https://www.youtube.com/watch?v=Tp2J8-L-fdA",
        "key_points": [
            "Axis, intervals, and rhythm checks in under 60 seconds",
            "ST elevation localization with the mnemonic PAILS",
            "When to call it STEMI vs pericarditis",
        ],
        "xp_reward": 15,
        "tags": ["ECG", "Emergency", "Rapid review"],
    },
    {
        "type": "question",
        "title": "Obstetrics MCQ",
        "topic": "OBGYN",
        "prompt": "A 26-year-old at 32 weeks has sudden painless vaginal bleeding. Fetal heart rate is normal. The most likely diagnosis is…",
        "options": [
            "Placenta previa",
            "Placental abruption",
            "Vasa previa",
            "Uterine rupture",
        ],
        "answer_index": 0,
        "explanation": "Painless third-trimester bleeding with a reassuring fetal status is classic for placenta previa; abruption is typically painful with distress.",
        "xp_reward": 25,
        "tags": ["High-yield", "OBGYN", "MCQ"],
    },
    {
        "type": "note",
        "title": "Microbiology Quick Sheet: Stains",
        "topic": "Microbiology",
        "sections": [
            "Gram-positive: purple (thick peptidoglycan)",
            "Ziehl–Neelsen: Mycobacteria (acid-fast due to mycolic acids)",
            "India ink: Cryptococcus neoformans capsule",
            "Giemsa: Plasmodium, Trypanosomes, Chlamydia",
        ],
        "clinical_pearl": "Think of India ink when you see meningitis in an HIV-positive patient with elevated opening pressure.",
        "xp_reward": 20,
        "tags": ["Micro", "Memory hacks", "Notes"],
    },
    {
        "type": "question",
        "title": "Pharmacology Flash Quiz",
        "topic": "Pharmacology",
        "prompt": "Which drug is the antidote for cyanide toxicity in a patient on nitroprusside?",
        "options": [
            "Methylene blue",
            "Hydroxocobalamin",
            "Atropine",
            "Sodium thiosulfate only",
        ],
        "answer_index": 1,
        "explanation": "Hydroxocobalamin binds cyanide to form cyanocobalamin; thiosulfate is adjunctive but slower alone.",
        "xp_reward": 25,
        "tags": ["Pharm", "Emergency", "MCQ"],
    },
    {
        "type": "video",
        "title": "Radiology: Chest X-ray Decoding",
        "topic": "Radiology",
        "video_url": "https://www.youtube.com/watch?v=3tYsxXn7glk",
        "key_points": [
            "ABCDE approach to any chest X-ray",
            "Spotting pneumothorax vs. pleural effusion quickly",
            "Recognizing miliary TB and cavitary lesions",
        ],
        "xp_reward": 15,
        "tags": ["Radiology", "Imaging", "Visual"],
    },
]

if "xp" not in st.session_state:
    st.session_state.xp = 80
if "streak" not in st.session_state:
    st.session_state.streak = 2
if "hearts" not in st.session_state:
    st.session_state.hearts = 3
if "last_visit" not in st.session_state:
    st.session_state.last_visit = date.today()
if "content_index" not in st.session_state:
    st.session_state.content_index = 0
if "completed_cards" not in st.session_state:
    st.session_state.completed_cards = set()
if "badges" not in st.session_state:
    st.session_state.badges = ["First Step", "ECG Rookie"]

# Update streak once per new day
_today = date.today()
if _today != st.session_state.last_visit:
    if (_today - st.session_state.last_visit).days == 1:
        st.session_state.streak += 1
    else:
        st.session_state.streak = 1
    st.session_state.last_visit = _today


# ---------------------------
# Helper functions
# ---------------------------


def award_xp(amount: int, reason: str) -> None:
    st.session_state.xp += amount
    st.toast(f"+{amount} XP · {reason}", icon="🎉")


def lose_heart(reason: str) -> None:
    if st.session_state.hearts > 0:
        st.session_state.hearts -= 1
    st.toast(f"-{1} heart · {reason}", icon="💔")


def advance_feed() -> None:
    st.session_state.content_index = (st.session_state.content_index + 1) % len(CONTENT_FEED)


# ---------------------------
# UI builders
# ---------------------------


def header() -> None:
    st.title("NEET PG Learning Feed")
    st.caption(
        "Instagram-style cards. Duolingo-style motivation. High-yield NEET PG prep in one place."
    )



def dashboard() -> None:
    level = 1 + st.session_state.xp // 150
    hearts = "❤️" * st.session_state.hearts + "🤍" * (5 - st.session_state.hearts)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("XP", st.session_state.xp)
    col2.metric("Level", level)
    col3.metric("Streak", f"{st.session_state.streak} days")
    col4.metric("Hearts", hearts)

    st.progress(min(st.session_state.xp % 150 / 150, 1.0), text="XP to next level")

    badge_cols = st.columns(3)
    for badge, container in zip(st.session_state.badges, badge_cols):
        container.write(f"🏅 {badge}")



def card_nav() -> None:
    left, center, right = st.columns([1, 2, 1])
    with left:
        st.button("Previous", on_click=lambda: setattr(st.session_state, "content_index", (st.session_state.content_index - 1) % len(CONTENT_FEED)))
    with center:
        st.write(f"Card {st.session_state.content_index + 1} / {len(CONTENT_FEED)}")
    with right:
        st.button("Next", on_click=advance_feed)



def render_video_card(card: Dict, idx: int) -> None:
    st.subheader(card["title"])
    st.write(f"Topic: {card['topic']}")
    st.video(card["video_url"])
    st.markdown("**Key points**")
    for point in card.get("key_points", []):
        st.write(f"• {point}")

    if idx not in st.session_state.completed_cards:
        if st.button("Mark watched and gain XP", key=f"video-complete-{idx}"):
            award_xp(card.get("xp_reward", 10), "Video mastered")
            st.session_state.completed_cards.add(idx)
    else:
        st.success("Marked as done. Keep the streak going!")

    st.caption("Tags: " + ", ".join(card.get("tags", [])))



def render_question_card(card: Dict, idx: int) -> None:
    st.subheader(card["title"])
    st.write(f"Topic: {card['topic']}")
    st.write(card["prompt"])

    with st.form(f"question-form-{idx}"):
        choice = st.radio("Your answer", card["options"], key=f"choice-{idx}")
        submitted = st.form_submit_button("Submit")

    if submitted:
        correct_option = card["options"][card["answer_index"]]
        if choice == correct_option:
            if idx not in st.session_state.completed_cards:
                award_xp(card.get("xp_reward", 20), "Correct MCQ")
                st.session_state.completed_cards.add(idx)
            st.success("Correct! 💯")
        else:
            lose_heart("Incorrect answer")
            st.error(f"Incorrect. Correct answer: {correct_option}")
        st.info(card.get("explanation", ""))

    st.caption("Tags: " + ", ".join(card.get("tags", [])))



def render_note_card(card: Dict, idx: int) -> None:
    st.subheader(card["title"])
    st.write(f"Topic: {card['topic']}")

    st.markdown("**Rapid-fire points**")
    st.write("\n".join([f"• {section}" for section in card.get("sections", [])]))

    st.info(card.get("clinical_pearl", ""))

    if idx not in st.session_state.completed_cards:
        if st.button("Save note & collect XP", key=f"note-save-{idx}"):
            award_xp(card.get("xp_reward", 15), "Note reviewed")
            st.session_state.completed_cards.add(idx)
    else:
        st.success("Saved. Review again tomorrow for extra recall!")

    st.caption("Tags: " + ", ".join(card.get("tags", [])))



def render_feed(card: Dict, idx: int) -> None:
    st.write("---")
    st.write(f"### {card['type'].title()} card")

    if card["type"] == "video":
        render_video_card(card, idx)
    elif card["type"] == "question":
        render_question_card(card, idx)
    else:
        render_note_card(card, idx)

    card_nav()



def dashboard_right_panel() -> None:
    st.markdown("### Study dashboard")
    xp_goal = 200
    st.progress(min(st.session_state.xp / xp_goal, 1.0), text="Daily XP goal: 200")

    col1, col2 = st.columns(2)
    col1.write("**Current path**")
    col1.write("Cardio ▶️ Pulmonary ▶️ Micro")
    col2.write("**Upcoming review**")
    col2.write("• Spaced repetition deck: 8 cards today\n• Timed MCQ drill: 10 questions")

    st.write("**Rewards queue**")
    st.write("• 150 XP: Unlock 'Chest X-ray Ninja' badge")
    st.write("• Complete 5 cards: +1 heart")
    st.write("• Keep streak 3+ days: Weekend challenge unlocked")

    st.write("**Leaderboard (friends)**")
    leaderboard = [
        ("You", st.session_state.xp),
        ("Arjun", 120),
        ("Meera", 95),
        ("Kabir", 60),
    ]
    for rank, (name, score) in enumerate(leaderboard, start=1):
        st.write(f"{rank}. {name} — {score} XP")


# ---------------------------
# App layout
# ---------------------------


header()

data_col, dashboard_col = st.columns([1.6, 1.2])

with data_col:
    current_idx = st.session_state.content_index
    render_feed(CONTENT_FEED[current_idx], current_idx)

with dashboard_col:
    dashboard()
    dashboard_right_panel()

st.write("---")
st.caption(
    "Tip: Come back tomorrow to keep your streak alive. XP, badges, and hearts carry across sessions via Streamlit session state."
)
