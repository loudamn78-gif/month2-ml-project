# Road Accident Severity | شدة الحوادث المرورية

منتج تعلم آلة يساعد المرور والإسعاف على معرفة الظروف المرتبطة بشدة الحوادث، للاستعداد وتوزيع الجهود بشكل أفضل
# 🚗 شدة الحوادث المرورية

إعداد: خلود السعدي

## المشكلة والمستخدم
موظف عمليات المرور أو الإسعاف يحتاج يعرف متى تكون ظروف الحوادث أشد عشان يقرر جاهزيته.
هذه أداة تجريبية تساعده على المقارنة، ولا تغني عن تقديره.

## كيف يحلها المنتج
- يختار الظروف ويقرأ الترجيح ودرجة الشدة
- **ساعات الأولوية:** أعلى 3 ساعات مع رسم لـ 24 ساعة
- **الشدة حسب المناوبة:** مقارنة الصباحية والمسائية والليلية
- **مقارنة:** سيناريوهين جنب بعض

![النتيجة](images/result.png)
![ساعات الأولوية](images/hours.png)

## إضافتي المميزة
التطبيق يقترح إجراء، والموظف يقدر يغيّره ويكتب السبب وينزّل قراره.
الفايدة: القرار بيد الموظف ويكون موثق.

## الموديل
- **جربت:** Logistic Regression و Random Forest و Gradient Boosting، مع Baseline
- **اخترت:** Random Forest لأنه الأعلى في Macro F1 بالـ Cross-Validation (38.72% مقابل 30.55% للـ Baseline)
- **المقياس:** Macro F1، لأن الـ Accuracy تخدع: الـ Baseline دقته 84.58% ولا يكتشف أي حادث خطير أو مميت
- **النتيجة على test:** Macro F1 38.27%، Accuracy 64.85%، اكتشاف الخطيرة 36.10% والمميتة 35.48%
- **Overfitting:** موجود (التدريب 51.52% مقابل 38.27% في الاختبار). تبسيط الموديل قلل الفرق في التحقق من 15.16 إلى 2.56 نقطة، لكن Validation F1 نزل إلى 29.80%، أقل من الـ Baseline. أبقيت depth=10, leaf=5

## الحدود
- يفوّت أغلب الحوادث الخطيرة والمميتة
- في الأنماط الجديدة يكتشف 25% من المميتة و32.90% من الخطيرة
- Logistic Regression يكتشف مميتة أكثر (57.48% مقابل 32.28%)، لكن Macro F1 و Accuracy عنده أقل
- المميتة في الاختبار 31 حالة فقط
- البيانات من أديس أبابا وليست من السعودية
- الدرجات ليست احتمالات حقيقية ولا تدل على عدد الحوادث
- الإضاءة تتعدل حسب الساعة بافتراض النهار من 6 إلى 18
- الإجراءات مقترحة وتحتاج اعتماد مختص

## الرابط والتشغيل
التطبيق: [https://accident-severity-lou.streamlit.app]

```bash
pip install -r requirements.txt
streamlit run app.py
```

<img width="300" alt="WhatsApp Image 2026-12-31 at 9 36 15 AM" src="https://github.com/user-attachments/assets/b0d566dd-b5da-4fff-88b8-46a23ee1e627" />
<img width="300" alt="WhatsApp Image 2026-12-31 at 9 36 15 AM (1)" src="https://github.com/user-attachments/assets/ff15ffdf-9c19-4302-8086-8fe31651aea9" />
<img width="300" alt="WhatsApp Image 2026-12-31 at 9 36 15 AM (2)" src="https://github.com/user-attachments/assets/c27762fb-30f6-43b8-9aeb-c4d0618517f2" />
<img width="300" alt="WhatsApp Image 2026-12-31 at 9 36 15 AM (3)" src="https://github.com/user-attachments/assets/e73e2a4d-09a1-4e53-a768-02165b19b50d" />
<img width="300" alt="WhatsApp Image 2026-12-31 at 9 36 15 AM (4)" src="https://github.com/user-attachments/assets/71f541be-93de-4019-afd4-c88e2f535a4a" />
<img width="300" alt="WhatsApp Image 2026-12-31 at 9 36 15 AM (5)" src="https://github.com/user-attachments/assets/b1cb9a9e-4a85-4f66-9cb0-1a2475dcf848" />

