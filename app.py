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

AR_COLS = {
    "Day_of_week": "اليوم", "Hour": "الساعة", "Age_band_of_driver": "عمر السائق",
    "Driving_experience": "خبرة السائق", "Types_of_Junction": "نوع التقاطع",
    "Road_surface_type": "سطح الطريق", "Light_conditions": "الإضاءة",
    "Weather_conditions": "الطقس",
}

def choose(col, label, default):
    values = list(options[col])
    index = values.index(default) if default in values else 0
    return st.selectbox(label, values, index=index, format_func=lambda v: AR.get(v, v))

def hour_label(h):
    return f"{h:02d}:00"

def risk_scores(cases):
    """درجة الشدة: مجموع درجتي الإصابة الخطيرة والمميتة (من 100)."""
    proba = pd.DataFrame(model.predict_proba(pd.DataFrame(cases)[columns]),
                         columns=model.classes_)
    return (proba["Serious Injury"] + proba["Fatal injury"]) * 100

def light_for_hour(hour, chosen):
    """افتراض: النهار من 6 صباحًا إلى 6 مساءً."""
    if 6 <= hour < 18:
        return "Daylight"
    return "Darkness - lights lit" if chosen == "Daylight" else chosen

st.title("🚗 شدة الحوادث المرورية")
st.write("أداة تجريبية تساعد موظف المرور أو الإسعاف على مقارنة شدة الحوادث المتوقعة حسب الظروف.")
st.caption("إعداد: خلود السعدي")
st.info("① اختر الظروف  ② اقرأ النتيجة  ③ اختر الإجراء واحفظه")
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

# الإضاءة المستخدمة في النتيجة تتبع الساعة، مثل تحليل الساعات
fixed_light = light_for_hour(hour, light)
if fixed_light != light:
    st.info(f"عدّلنا الإضاءة حسب الساعة إلى: {AR.get(fixed_light, fixed_light)}")

inputs = {
    "Day_of_week": day, "Hour": hour, "Age_band_of_driver": age,
    "Driving_experience": experience, "Types_of_Junction": junction,
    "Road_surface_type": surface, "Light_conditions": fixed_light,
    "Weather_conditions": weather,
}

# نمرر اختيار المستخدم الأصلي حتى يبقى نوع الظلام في ساعات الليل
risk = risk_scores([
    {**inputs, "Hour": h, "Light_conditions": light_for_hour(h, light)}
    for h in range(24)
])

st.subheader("2. النتيجة والقرار")
result_tab, hours_tab, shift_tab, compare_tab = st.tabs(
    ["🎯 النتيجة", "⏰ ساعات الأولوية", "🗓️ الشدة حسب المناوبة", "⚖️ مقارنة"])

with result_tab:
    row = pd.DataFrame([inputs])[columns]
    prediction = model.predict(row)[0]
    scores = dict(zip(model.classes_, model.predict_proba(row)[0]))
    if prediction == "Slight Injury":
        st.success("الترجيح: إصابة بسيطة. القرار: استعداد معتاد، "
                   "ولا تعتبرها ضمانًا أن الحادث بسيط.")
    elif prediction == "Serious Injury":
        st.warning("الترجيح: إصابة خطيرة. القرار: ارفع جاهزية الإسعاف.")
    else:
        st.error("الترجيح: إصابة مميتة. القرار: أعطِ هذه الظروف أولوية عالية.")
    st.metric("درجة الشدة (من 100)", f"{risk_scores([inputs]).iloc[0]:.0f}")
    st.caption("مجموع درجتي الخطيرة والمميتة. تستخدم لمقارنة الظروف.")
    st.caption("الترجيح هو الفئة الأعلى لوحدها، فممكن يكون «بسيطة» ودرجة الشدة مرتفعة.")
    st.write("**درجة الموديل لكل فئة:**")
    for name in ["Slight Injury", "Serious Injury", "Fatal injury"]:
        st.write(f"{AR[name]}: {scores[name] * 100:.0f}%")
        st.progress(float(scores[name]))
    st.caption("درجات للمقارنة، وليست احتمالات حقيقية لوقوع الإصابة.")

    st.subheader("3. اختر الإجراء")
    actions = ["استعداد معتاد", "تنبيه أقرب فرقة إسعاف", "رفع جاهزية الإسعاف"]
    suggested = {"Slight Injury": 0, "Serious Injury": 2, "Fatal injury": 2}[prediction]
    choice = st.radio(f"المقترح: {actions[suggested]}", actions, index=suggested)
    reason = st.text_input("سبب اختيارك (اختياري)")
    record = pd.DataFrame([{
        **{AR_COLS[k]: hour_label(v) if k == "Hour" else AR.get(v, v)
           for k, v in inputs.items()},
        "المقترح": actions[suggested], "القرار": choice, "السبب": reason,
    }])
    st.download_button("⬇️ حفظ القرار", record.to_csv(index=False).encode("utf-8-sig"),
                       "decision.csv", "text/csv")

with hours_tab:
    st.write("**أعلى 3 ساعات في درجة الشدة:**")
    for h, value in risk.nlargest(3).items():
        st.write(f"🔴 الساعة {hour_label(h)} (الدرجة {value:.0f})")
    chart = risk.copy()
    chart.index = [hour_label(h) for h in range(24)]
    st.bar_chart(chart)
    st.caption("الترتيب حسب شدة الحادث إذا وقع، وليس حسب عدد الحوادث أو احتمال وقوعها. "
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
    plan.insert(0, "ترتيب الشدة", [1, 2, 3])

    if gap < 2:
        st.info("الفروق في الشدة بين الورديات صغيرة، لا تغيّر التوزيع بناءً عليها.")
    else:
        st.warning(f"أعلى درجة شدة في الوردية {plan.iloc[0]['الوردية']}. "
                   "راجع عدد البلاغات قبل توزيع الإسعاف.")
    st.dataframe(plan, hide_index=True)
    st.download_button("⬇️ تنزيل الجدول", plan.to_csv(index=False).encode("utf-8-sig"),
                       "shift_severity.csv", "text/csv")

with compare_tab:
    st.write("السيناريو الأول هو اختياراتك فوق. غيّر ما تريد للثاني.")
    second = dict(inputs)
    second["Hour"] = st.selectbox("الساعة (الثاني)", list(range(24)),
                                  index=hour, format_func=hour_label)
    second["Weather_conditions"] = choose("Weather_conditions", "الطقس (الثاني)", weather)
    second["Light_conditions"] = choose("Light_conditions", "الإضاءة (الثاني)", light)
    second["Road_surface_type"] = choose("Road_surface_type", "سطح الطريق (الثاني)", surface)
    second_light = light_for_hour(second["Hour"], second["Light_conditions"])
    if second_light != second["Light_conditions"]:
        st.info(f"عدّلنا إضاءة الثاني حسب الساعة إلى: {AR.get(second_light, second_light)}")
        second["Light_conditions"] = second_light
    first_risk, second_risk = risk_scores([inputs, second])
    st.write(f"درجة شدة الأول: {first_risk:.0f} | درجة شدة الثاني: {second_risk:.0f}")
    if round(first_risk) == round(second_risk):
        st.info("السيناريوان متقاربان.")
    elif first_risk > second_risk:
        st.error("درجة الشدة أعلى في السيناريو الأول.")
    else:
        st.error("درجة الشدة أعلى في السيناريو الثاني.")
