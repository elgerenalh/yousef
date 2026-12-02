from datetime import datetime
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="لوحة تتبع تالتة ثانوي",
    page_icon="🎓",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp { direction: rtl; text-align: right; }
    h1, h2, h3, p, label, div { text-align: right; }
    </style>
    """,
    unsafe_allow_html=True,
)

TRACK_SUBJECTS = {
    "علمي علوم": {
        "اللغة العربية": 12,
        "اللغة الإنجليزية": 12,
        "الفيزياء": 8,
        "الكيمياء": 5,
        "الأحياء": 6,
        "الجيولوجيا": 5,
    },
    "علمي رياضة": {
        "اللغة العربية": 12,
        "اللغة الإنجليزية": 12,
        "الفيزياء": 8,
        "الكيمياء": 5,
        "الرياضيات البحتة": 8,
        "الرياضيات التطبيقية": 6,
    },
    "أدبي": {
        "اللغة العربية": 12,
        "اللغة الإنجليزية": 12,
        "التاريخ": 8,
        "الجغرافيا": 5,
        "الفلسفة والمنطق": 8,
        "علم النفس والاجتماع": 6,
    },
}

if "track" not in st.session_state:
  st.session_state.track = "علمي علوم"
  st.session_state.progress = {
      sub: {"done": 0, "total": total}
      for sub, total in TRACK_SUBJECTS["علمي علوم"].items()
  }
  st.session_state.exams = [
      {
          "المادة": "الفيزياء",
          "الامتحان": "شامل الفصل الأول",
          "الدرجة": 48.0,
          "النهاية": 60.0,
          "النسبة %": 80.0,
          "التاريخ": "2026-11-15",
      },
      {
          "المادة": "الكيمياء",
          "الامتحان": "شامل الباب الأول",
          "الدرجة": 54.0,
          "النهاية": 60.0,
          "النسبة %": 90.0,
          "التاريخ": "2026-11-22",
      },
  ]

st.title("🎓 لوحة تتبع منهج وامتحانات تالتة ثانوي")
st.caption("سجّل إنجازك في الدروس ودرجات الامتحانات الشاملة وتابع تطور مستواك لحظياً")

selected_track = st.selectbox(
    "اختر الشعبة الدراسية:",
    list(TRACK_SUBJECTS.keys()),
    index=list(TRACK_SUBJECTS.keys()).index(st.session_state.track),
)

if selected_track != st.session_state.track:
  st.session_state.track = selected_track
  st.session_state.progress = {
      sub: {"done": 0, "total": total}
      for sub, total in TRACK_SUBJECTS[selected_track].items()
  }
  st.rerun()

total_lessons = sum(v["total"] for v in st.session_state.progress.values())
done_lessons = sum(v["done"] for v in st.session_state.progress.values())
overall_pct = (done_lessons / total_lessons * 100) if total_lessons > 0 else 0.0

exams_list = st.session_state.exams
avg_score = (
    sum(e["النسبة %"] for e in exams_list) / len(exams_list)
    if exams_list
    else 0.0
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("نسبة إنهاء المنهج", f"{overall_pct:.1f}%")
col2.metric("المنجز من المنهج", f"{done_lessons} / {total_lessons}")
col3.metric("عدد الشوامل", f"{len(exams_list)}")
col4.metric("متوسط درجات الشوامل", f"{avg_score:.1f}%")

st.divider()

left_col, right_col = st.columns([1.1, 1])

with left_col:
  st.subheader("📚 تقدم المنهج لكل مادة")
  for sub, info in st.session_state.progress.items():
    c_name, c_btns = st.columns([3, 1.3])
    pct = info["done"] / info["total"] if info["total"] > 0 else 0.0
    with c_name:
      st.write(f"**{sub}** — ({info['done']} من {info['total']}) | **{pct*100:.0f}%**")
      st.progress(pct)
    with c_btns:
      b1, b2 = st.columns(2)
      if b1.button("➕", key=f"add_{sub}", help="إضافة درس/فصل منجز"):
        if info["done"] < info["total"]:
          st.session_state.progress[sub]["done"] += 1
          st.rerun()
      if b2.button("➖", key=f"sub_{sub}", help="تراجع"):
        if info["done"] > 0:
          st.session_state.progress[sub]["done"] -= 1
          st.rerun()

with right_col:
  st.subheader("📈 منحنى درجات الامتحانات الشاملة")

  if exams_list:
    df = pd.DataFrame(exams_list)
    filter_opts = ["كل المواد"] + list(st.session_state.progress.keys())
    chosen_filter = st.selectbox("تصفية الرسم البياني حسب المادة:", filter_opts)

    filtered_df = (
        df if chosen_filter == "كل المواد" else df[df["المادة"] == chosen_filter]
    )
    if not filtered_df.empty:
      chart_df = filtered_df[["الامتحان", "النسبة %"]].set_index("الامتحان")
      st.line_chart(chart_df, height=240)
    else:
      st.info("لا توجد امتحانات مسجلة لهذه المادة بعد.")
  else:
    st.info("أضف أول امتحان شامل ليظهر الرسم البياني هنا.")

  with st.form("add_exam_form", clear_on_submit=True):
    st.write("**➕ تسجيل امتحان شامل جديد**")
    ex_sub = st.selectbox("المادة", list(st.session_state.progress.keys()))
    ex_title = st.text_input("اسم الامتحان", placeholder="مثال: شامل الفصل الثاني")
    sc1, sc2 = st.columns(2)
    ex_score = sc1.number_input("درجتك", min_value=0.0, value=50.0, step=0.5)
    ex_max = sc2.number_input("الدرجة النهائية", min_value=1.0, value=60.0, step=1.0)
    submitted = st.form_submit_button("حفظ الدرجة وتحديث الرسم")

    if submitted:
      if ex_score > ex_max:
        st.warning("درجتك لا يمكن أن تكون أكبر من الدرجة النهائية.")
      else:
        pct_val = round((ex_score / ex_max) * 100, 1)
        st.session_state.exams.append({
            "المادة": ex_sub,
            "الامتحان": ex_title.strip() or f"شامل {ex_sub}",
            "الدرجة": ex_score,
            "النهاية": ex_max,
            "النسبة %": pct_val,
            "التاريخ": datetime.now().strftime("%Y-%m-%d"),
        })
        st.rerun()

if exams_list:
  st.divider()
  st.subheader("📋 سجل الامتحانات المسجلة")
  st.dataframe(pd.DataFrame(exams_list), use_container_width=True, hide_index=True)
