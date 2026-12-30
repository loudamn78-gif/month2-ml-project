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

st.title("🚗 شدة الحوادث المرورية")
st.caption("إعداد: خلود السعدي")
st.write("اختر ظروف الحادث لمعرفة مستوى الشدة المتوقع، للمساعدة في التخطيط.")

inputs = {
    "Day_of_week": choose("Day_of_week", "اليوم", "Sunday"),
    "Hour": st.selectbox("الساعة", list(range(24)), index=17,
                         format_func=lambda h: f"{h:02d}:00"),
    "Age_band_of_driver": choose("Age_band_of_driver", "عمر السائق", "18-30"),
    "Driving_experience": choose("Driving_experience", "خبرة السائق", "2-5yr"),
    "Types_of_Junction": choose("Types_of_Junction", "نوع التقاطع", "No junction"),
    "Road_surface_type": choose("Road_surface_type", "سطح الطريق", "Asphalt roads"),
    "Light_conditions": choose("Light_conditions", "الإضاءة", "Daylight"),
    "Weather_conditions": choose("Weather_conditions", "الطقس", "Normal"),
}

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

# ===== الإضافة: ساعات الأولوية =====
st.subheader("⏰ ساعات الأولوية")
st.write("يقارن الساعات الـ24 بنفس الظروف المختارة، للمساعدة في توزيع الدوريات والإسعاف.")

if st.button("اعرض ساعات الأولوية"):
    # نكرر نفس الظروف 24 مرة ونغير الساعة فقط
    day = pd.DataFrame([{**inputs, "Hour": h} for h in range(24)])[columns]
    proba = pd.DataFrame(model.predict_proba(day), columns=model.classes_)
    risk = (proba["Serious Injury"] + proba["Fatal injury"]) * 100
    risk.index = [f"{h:02d}:00" for h in range(24)]

    st.write("**أعلى 3 ساعات:**")
    for hour, value in risk.nlargest(3).items():
        st.write(f"🔴 الساعة {hour} (الدرجة {value:.0f})")
    st.bar_chart(risk)
    st.caption("الدرجة = مجموع درجتي الإصابة الخطيرة والمميتة. "
               "هي للمقارنة بين الساعات وليست احتمالًا حقيقيًا. "
               "الإضاءة تبقى كما اخترتها لكل الساعات.")

st.warning(
    "⚠️ أداة مساعدة للتخطيط ولا يعتمد عليها وحدها. في الاختبار اكتشف الموديل "
    "35% فقط من الحوادث المميتة و36% من الخطيرة. البيانات من أديس أبابا "
    "وليست من السعودية."
)
