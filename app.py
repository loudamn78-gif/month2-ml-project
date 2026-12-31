import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="شدة الحوادث المرورية", page_icon="🚗")
st.markdown("<style>.stApp {direction: rtl; text-align: right;}"
            "[data-testid='stVegaLiteChart'], [data-testid='stDataFrame'] {direction: ltr;}</style>",
            unsafe_allow_html=True)

@st.cache_resource
def load_files():
    return joblib.load("model.joblib"), joblib.load("columns.joblib")

model, columns = load_files()
prep = model.named_steps["prep"]
options = dict(zip(prep.transformers_[0][2], prep.named_transformers_["cat"].categories_))

AR = {
    "Monday": "الاثنين", "Tuesday": "الثلاثاء", "Wednesday": "الأربعاء",
    "Thursday": "الخميس", "Friday": "الجمعة", "Saturday": "السبت", "Sunday": "الأحد",
    "Under 18": "أقل من 18", "18-30": "من 18 إلى 30", "31-50": "من 31 إلى 50",
    "Over 51": "أكبر من 51", "Below 1yr": "أقل من سنة", "1-2yr": "سنة إلى سنتين",
    "2-5yr": "سنتين إلى 5", "5-10yr": "5 إلى 10 سنوات", "Above 10yr": "أكثر من 10 سنوات",
    "No Licence": "بدون رخصة", "No junction": "بدون تقاطع", "Y Shape": "تقاطع Y",
    "T Shape": "تقاطع T", "X Shape": "تقاطع X", "O Shape": "دوار",
    "Crossing": "تقاطع متعامد", "Asphalt roads": "إسفلت",
    "Asphalt roads with some distress": "إسفلت فيه تلف", "Earth roads": "ترابي",
    "Gravel roads": "حصوي", "Daylight": "نهار",
    "Darkness - lights lit": "ظلام مع إنارة تعمل",
    "Darkness - lights unlit": "ظلام مع إنارة مطفأة",
    "Darkness - no lighting": "ظلام بدون إنارة", "Normal": "عادي", "Raining": "ممطر",
    "Raining and Windy": "مطر ورياح", "Cloudy": "غائم", "Windy": "رياح", "Snow": "ثلج",
    "Fog or mist": "ضباب", "Other": "أخرى", "Unknown": "غير معروف",
    "unknown": "غير معروف",
    "Slight Injury": "إصابة بسيطة", "Serious Injury": "إصابة خطيرة",
    "Fatal injury": "إصابة مميتة",
}

def choose(col, label, default):
    values = list(options[col])
    index = values.index(default) if default in values else 0
    return st.selectbox(label, values, index=index, format_func=lambda v: AR.get(v, v))

def hour_label(h):
    return f"{h:02d}:00"

def risk_scores(cases):
    """مجموع درجتي الإصابة الخطيرة والمميتة (من 100)."""
    proba = pd.DataFrame(model.predict_proba(pd.DataFrame(cases)[columns]),
                         columns=model.classes_)
    return (proba["Serious Injury"] + proba["Fatal injury"]) * 100

def light_for_hour(hour, chosen):
    """افتراض: النهار من 6 صباحًا إلى 6 مساءً."""
    if 6 <= hour < 18:
        return "Daylight"
    return "Darkness - lights lit" if chosen == "Daylight" else chosen

st.title("🚗 شدة الحوادث المرورية")
st.write("أداة تساعد موظف العمليات في المرور أو الإسعاف على تحديد متى تُرفع الجاهزية.")
st.caption("إعداد: خلود السعدي")
st.warning(
    "⚠️ أداة مساعدة للتخطيط ولا يعتمد عليها وحدها. في الاختبار اكتشف الموديل "
    "35% فقط من الحوادث المميتة و36% من الخطيرة. البيانات من أديس أبابا "
    "وليست من السعودية."
)

st.subheader("1. حدد ظروف الحادث")
right, left = st.columns(2)
with right:
    day = choose("Day_of_week", "اليوم", "Sunday")
    hour = st.selectbox("الساعة", list(range(24)), index=17, format_func=hour_label)
    age = choose("Age_band_of_driver", "عمر السائق", "18-30")
    experience = choose("Driving_experience", "خبرة السائق", "2-5yr")
with left:
    junction = choose("Types_of_Junction", "نوع التقاطع", "No junction")
    surface = choose("Road_surface_type", "سطح الطريق", "Asphalt roads")
    light = choose("Light_conditions", "الإضاءة", "Daylight")
    weather = choose("Weather_conditions", "الطقس", "Normal")

inputs = {
    "Day_of_week": day, "Hour": hour, "Age_band_of_driver": age,
    "Driving_experience": experience, "Types_of_Junction": junction,
    "Road_surface_type": surface, "Light_conditions": light,
    "Weather_conditions": weather,
}

risk = risk_scores([
    {**inputs, "Hour": h, "Light_conditions": light_for_hour(h, light)}
    for h in range(24)
])

st.subheader("2. النتيجة والقرار")
result_tab, hours_tab, shift_tab, compare_tab = st.tabs(
    ["🎯 النتيجة", "⏰ ساعات الأولوية", "🗓️ خطة المناوبة", "⚖️ مقارنة"])

with result_tab:
    row = pd.DataFrame([inputs])[columns]
    prediction = model.predict(row)[0]
    scores = dict(zip(model.classes_, model.predict_proba(row)[0]))
    if prediction == "Slight Injury":
        st.success("الترجيح: إصابة بسيطة. القرار: استعداد معتاد ولا تقلله.")
    elif prediction == "Serious Injury":
        st.warning("الترجيح: إصابة خطيرة. القرار: ارفع جاهزية الإسعاف.")
    else:
        st.error("الترجيح: إصابة مميتة. القرار: أعط هذه الظروف أولوية عالية.")
    st.write("**درجة الموديل لكل فئة:**")
    for name in ["Slight Injury", "Serious Injury", "Fatal injury"]:
        st.write(f"{AR[name]}: {scores[name] * 100:.0f}%")
        st.progress(float(scores[name]))
    st.caption("درجات للمقارنة، وليست احتمالات حقيقية لوقوع الإصابة.")

with hours_tab:
    st.write("**أعلى 3 ساعات:**")
    for h, value in risk.nlargest(3).items():
        st.write(f"🔴 الساعة {hour_label(h)} (الدرجة {value:.0f})")
    chart = risk.copy()
    chart.index = [hour_label(h) for h in range(24)]
    st.bar_chart(chart)
    st.caption("الترتيب حسب شدة الحادث إذا وقع، وليس حسب عدد الحوادث. "
               "النهار من 6 صباحًا إلى 6 مساءً.")

with shift_tab:
    shifts = [
        ("الصباحية", "06:00 - 14:00", list(range(6, 14))),
        ("المسائية", "14:00 - 22:00", list(range(14, 22))),
        ("الليلية", "22:00 - 06:00", [22, 23, 0, 1, 2, 3, 4, 5]),
    ]
    plan = pd.DataFrame([
        {"الوردية": name, "الوقت": time, "متوسط الدرجة": risk.loc[hrs].mean(),
         "أعلى ساعة": hour_label(risk.loc[hrs].idxmax())}
        for name, time, hrs in shifts
    ]).sort_values("متوسط الدرجة", ascending=False)
    gap = plan["متوسط الدرجة"].max() - plan["متوسط الدرجة"].min()
    plan["متوسط الدرجة"] = plan["متوسط الدرجة"].round().astype(int)
    plan.insert(0, "الأولوية", [1, 2, 3])

    if gap < 2:
        st.info("الفروق بين الورديات صغيرة، لا تغيّر التوزيع بناءً عليها وحدها.")
    else:
        st.error(f"ابدأ بتعزيز الوردية {plan.iloc[0]['الوردية']}.")
    st.dataframe(plan, hide_index=True)
    st.download_button("⬇️ تنزيل الخطة", plan.to_csv(index=False).encode("utf-8-sig"),
                       "shift_plan.csv", "text/csv")

with compare_tab:
    st.write("السيناريو الأول هو اختياراتك فوق. غيّر ما تريد للثاني.")
    second = dict(inputs)
    second["Hour"] = st.selectbox("الساعة (الثاني)", list(range(24)),
                                  index=hour, format_func=hour_label)
    second["Weather_conditions"] = choose("Weather_conditions", "الطقس (الثاني)", weather)
    second["Light_conditions"] = choose("Light_conditions", "الإضاءة (الثاني)", light)
    second["Road_surface_type"] = choose("Road_surface_type", "سطح الطريق (الثاني)", surface)
    first_risk, second_risk = risk_scores([inputs, second])
    st.write(f"درجة الأول: {first_risk:.0f} | درجة الثاني: {second_risk:.0f}")
    if round(first_risk) == round(second_risk):
        st.info("السيناريوان متقاربان.")
    elif first_risk > second_risk:
        st.error("الأولوية للسيناريو الأول.")
    else:
        st.error("الأولوية للسيناريو الثاني.")
