# 🤖 RAG Chat (Gemini + Streamlit)

تطبيق ويب مبني بـ **Streamlit** و**LangChain / FAISS** و**Google Gemini API** يتيح رفع ملفات (`PDF`, `TXT`, `MD`) وطرح أسئلة عليها بالعربية أو الإنجليزية والحصول على إجابات موثّقة من محتوى الملفات فقط (Retrieval-Augmented Generation).

🔗 **الرابط المباشر للتطبيق:**  
https://rag-chat-6b3rcxrvftpamzjo2ppvpp.streamlit.app/

---

## ✨ المميزات
* **دعم ثنائي اللغة:** اسأل وأجب بالعربية أو الإنجليزية.
* **رفع وفهرسة ملفات الجلسة:** دعم صيغ `PDF` و`TXT` و`MD` مع بناء فهرس FAISS للاسترجاع.
* **تحكم بالاسترجاع:** تعديل حد المسافة (`L2`) وعدد المقاطع المسترجعة (`k`) واسم نموذج Gemini من الشريط الجانبي.
* **إدارة آمنة للمفتاح:** قراءة `GEMINI_API_KEY` من السيرفر فقط عبر `st.secrets` أو متغيرات البيئة دون إظهاره أو طلبه في الواجهة.
* **استقرار العرض:** استخدام رموز تعبيرية (`🧑🏽‍💻` / `🤖`) كـ `avatar` في `st.chat_message` لتفادي أخطاء `FileNotFoundError` و`MediaFileStorageError`.
* **متوافق مع الأجهزة:** يعمل عبر أي متصفح حديث على الكمبيوتر أو الموبايل (الشريط الجانبي يُطوى تلقائياً على الهاتف ويُفتح من زر الزاوية العلوية اليسرى).

---

## 🛠️ التقنيات المستخدمة
* **الواجهة والاستضافة:** Streamlit / Streamlit Community Cloud
* **الاسترجاع والفهرسة (RAG):** LangChain + FAISS
* **النموذج اللغوي:** Google Gemini API (`gemini-3.5-flash-lite` أو حسب الإعداد الافتراضي في `app.py`)

---

## 🔒 إعداد `GEMINI_API_KEY` (مهم جداً)
التطبيق لا يعرض خانة إدخال للمفتاح في الواجهة، ويتوقف عن التنفيذ تلقائياً إذا لم يجد المفتاح مضبوطاً على السيرفر أو محلياً.

### على Streamlit Community Cloud
1. افتح لوحة التحكم للتطبيق واضغط **Manage app** ثم **Settings** ثم **Secrets**.
2. أضف السطر التالي:
   ```toml
   GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
---

<h2 dir="rtl">🆚&rlm; لماذا يختلف هذا المشروع؟</h2>
<table dir="rtl">
  <thead>
    <tr>
      <th align="right">المعيار</th>
      <th align="right">الذكاء الاصطناعي العام</th>
      <th align="right">مشروع <span dir="ltr">RAG Chat</span></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="right"><strong>مصدر الإجابة</strong></td>
      <td align="right">المعرفة العامة (قد يخلق هلوسة)</td>
      <td align="right">محتوى الملفات المرفوعة فقط عبر <code>FAISS</code></td>
    </tr>
    <tr>
      <td align="right"><strong>التحكم بالاسترجاع</strong></td>
      <td align="right">غير متاح للمستخدم</td>
      <td align="right">ضبط <code>k</code> وحد المسافة <code>L2</code> واسم النموذج من الشريط الجانبي</td>
    </tr>
    <tr>
      <td align="right"><strong>حماية المفاتيح</strong></td>
      <td align="right">قد تتطلب إدخالاً من المستخدم</td>
      <td align="right">قراءة <code>GEMINI_API_KEY</code> من السيرفر (<code>st.secrets</code> / البيئة)</td>
    </tr>
    <tr>
      <td align="right"><strong>الجاهزية للنشر</strong></td>
      <td align="right">أداة عامة</td>
      <td align="right">تطبيق ويب منشور على <span dir="ltr">Streamlit Cloud</span> بهيكلة مفصولة (<code>app.py</code> و <code>rag_engine.py</code>)</td>
    </tr>
  </tbody>
</table>

</div>

---

<div dir="rtl">

## 🎛️ فهم `k` و `L2` في الاسترجاع

<ul>
  <li dir="rtl"><strong><code>k</code> (الكمية):</strong> عدد المقاطع النصية المسترجعة من الفهرس قبل صياغة الإجابة.</li>
  <li dir="rtl"><strong><code>L2</code> (درجة القرب):</strong> مقياس المسافة بين السؤال والمقطع (كلما كان الرقم أصغر كان المقطع أقرب). القيمة الصغيرة جداً قد ترفض إجابات صحيحة بصياغة مختلفة، والقيمة الكبيرة جداً قد تُدخل مقاطع ضعيفة الصلة.</li>
</ul>

</div>
