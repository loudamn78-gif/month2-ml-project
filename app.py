import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="شدة الحوادث المرورية", page_icon="🚗")
st.markdown("<style>.stApp {direction: rtl; text-align: right;}"
            "[data-testid='stVegaLiteChart'] {direction: ltr;}</style>",
            unsafe_allow_html=True)

@st.cache_resource
def load_files():
    return joblib.load("model.joblib"), joblib.load("columns.joblib")

model, columns = load_files()

prep = model.named_steps["prep"]
cat_cols = prep.transformers_[0][2]
options = dict(zip(cat_cols, prep.named_transformers_["cat"].categories_))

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
    """درجة كل حالة = مجموع درجتي الإصابة الخطيرة والمميتة (من 100)."""
    data = pd.DataFrame(cases)[columns]
    proba = pd.DataFrame(model.predict_proba(data), columns=model.classes_)
    return (proba["Serious Injury"] + proba["Fatal injury"]) * 100

def light_for_hour(hour, chosen):
    """افتراض: النهار من 6 صباحًا إلى 6 مساءً."""
    if 6 <= hour < 18:
        return "Daylight"
    return "Darkness - lights lit" if chosen == "Daylight" else chosen

st.title("🚗 شدة الحوادث المرورية")
st.caption("إعداد: خلود السعدي")
st.write("اختر ظروف الحادث لمعرفة مستوى الشدة المتوقع، للمساعدة في التخطيط.")

inputs = {
    "Day_of_week": choose("Day_of_week", "اليوم", "Sunday"),
    "Hour": st.selectbox("الساعة", list(range(24)), index=17, format_func=hour_label),
    "Age_band_of_driver": choose("Age_band_of_driver", "عمر السائق", "18-30"),
    "Driving_experience": choose("Driving_experience", "خبرة السائق", "2-5yr"),
    "Types_of_Junction": choose("Types_of_Junction", "نوع التقاطع", "No junction"),
    "Road_surface_type": choose("Road_surface_type", "سطح الطريق", "Asphalt roads"),
    "Light_conditions": choose("Light_conditions", "الإضاءة", "Daylight"),
    "Weather_conditions": choose("Weather_conditions", "الطقس", "Normal"),
}

# ===== النتيجة الأساسية =====
if st.button("اعرض النتيجة", type="primary"):
    row = pd.DataFrame([inputs])[columns]
    prediction = model.predict(row)[0]
    scores = dict(zip(model.classes_, model.predict_proba(row)[0]))

    if prediction == "Slight Injury":
        st.success("الترجيح: إصابة بسيطة. حافظ على الاستعداد المعتاد ولا تقلله.")
    elif prediction == "Serious Injury":
        st.warning("الترجيح: إصابة خطيرة. يُنصح برفع جاهزية الإسعاف.")
    else:
        st.error("الترجيح: إصابة مميتة. يُنصح بإعطاء هذه الظروف أولوية عالية.")

    st.subheader("درجة الموديل لكل فئة")
    for name in ["Slight Injury", "Serious Injury", "Fatal injury"]:
        st.write(f"{AR[name]}: {scores[name] * 100:.0f}%")
        st.progress(float(scores[name]))
    st.caption("هذه درجات من الموديل للمقارنة، وليست احتمالات حقيقية لوقوع الإصابة.")

# ===== ساعات الأولوية =====
st.subheader("⏰ ساعات الأولوية")
st.write("يقارن الساعات الـ24، للمساعدة في توزيع الدوريات والإسعاف.")
st.caption("الترتيب حسب شدة الحادث إذا وقع، وليس حسب عدد الحوادث في كل ساعة.")
if st.button("اعرض ساعات الأولوية"):
    cases = [
        {**inputs, "Hour": h,
         "Light_conditions": light_for_hour(h, inputs["Light_conditions"])}
        for h in range(24)
    ]
    risk = risk_scores(cases)
    risk.index = [hour_label(h) for h in range(24)]

    st.write("**أعلى 3 ساعات:**")
    for hour, value in risk.nlargest(3).items():
        st.write(f"🔴 الساعة {hour} (الدرجة {value:.0f})")
    st.bar_chart(risk)
    st.caption("الإضاءة تتغير مع الساعة: نهار من 6 صباحًا إلى 6 مساءً، وظلام بعدها. "
               "الدرجة للمقارنة وليست احتمالًا حقيقيًا.")

# ===== مقارنة سيناريوين =====
st.subheader("⚖️ مقارنة سيناريوين")
st.write("السيناريو الأول هو اختياراتك فوق. غيّر ما تريد للسيناريو الثاني.")

second = dict(inputs)
second["Hour"] = st.selectbox("الساعة (الثاني)", list(range(24)),
                              index=inputs["Hour"], format_func=hour_label)
second["Weather_conditions"] = choose("Weather_conditions", "الطقس (الثاني)",
                                      inputs["Weather_conditions"])
second["Light_conditions"] = choose("Light_conditions", "الإضاءة (الثاني)",
                                    inputs["Light_conditions"])
second["Road_surface_type"] = choose("Road_surface_type", "سطح الطريق (الثاني)",
                                     inputs["Road_surface_type"])

if st.button("قارن"):
    first_risk, second_risk = risk_scores([inputs, second])
    st.write(f"درجة الأول: {first_risk:.0f}")
    st.write(f"درجة الثاني: {second_risk:.0f}")

    if round(first_risk) == round(second_risk):
        st.info("السيناريوان متقاربان.")
    elif first_risk > second_risk:
        st.error("الأولوية للسيناريو الأول.")
    else:
        st.error("الأولوية للسيناريو الثاني.")
    st.caption("الدرجة للمقارنة فقط، وليست احتمالًا حقيقيًا.")

st.warning(
    "⚠️ أداة مساعدة للتخطيط ولا يعتمد عليها وحدها. في الاختبار اكتشف الموديل "
    "35% فقط من الحوادث المميتة و36% من الخطيرة. البيانات من أديس أبابا "
    "وليست من السعودية."
)
