<div dir="rtl" align="center">

<img src="assets/hero-banner.png" alt="ديوان العرب — أكبر مكتبة شعر عربي مفتوحة المصدر" width="100%" />

<br />

### ✦ «ديوان العرب» — أكبر موسوعة ومكتبة شعر عربي مفتوحة المصدر للمطوّرين والباحثين والذكاء الاصطناعي ✦

<p>
  <a href="https://github.com/Hzifa33/diwan-al-arab/releases/tag/v2.0.0"><img src="assets/badges/hero-release.png" width="132" height="26" alt="الإصدار الرسمي v2.0.0" /></a>
  <a href="#formats"><img src="assets/badges/hero-formats.png" width="218" height="26" alt="الصيغ القياسية: SQLite · Parquet · JSONL" /></a>
  <a href="https://github.com/Hzifa33/diwan-al-arab/actions/workflows/build-and-publish-dataset.yml"><img src="assets/badges/hero-workflow.png" width="165" height="26" alt="البناء والتحقق الآلي عبر GitHub Actions" /></a>
  <a href="LICENSE"><img src="assets/badges/hero-license.png" width="172" height="26" alt="رخصة مفتوحة MIT · Croissant" /></a>
</p>

<p>
  <a href="#about">عن الديوان</a> &nbsp;•&nbsp;
  <a href="#stats">الإحصاءات</a> &nbsp;•&nbsp;
  <a href="#formats">الصيغ والتحميل</a> &nbsp;•&nbsp;
  <a href="#schema">البنية العلائقية</a> &nbsp;•&nbsp;
  <a href="#usage">أمثلة الاستخدام</a> &nbsp;•&nbsp;
  <a href="#workflow">الأتمتة والهيكل</a> &nbsp;•&nbsp;
  <a href="README.en.md">English</a>
</p>

</div>

---

<div dir="rtl">

<a id="about"></a>

## <img src="assets/icons/database.svg" width="22" height="22" alt="" /> &nbsp;عن «ديوان العرب»

**ديوان العرب** (`Diwan Al-Arab`) هو أكبر مكتبة وموسوعة شعرية عربية مفتوحة المصدر على الإطلاق، أُنشئت لتكون المرجع الرقمي الحرّ والمستقلّ للشعر العربي عبر جميع عصوره؛ من المعلّقات والشعر الجاهلي وصدر الإسلام وبني أميّة والعباسيين والأندلس، وصولاً إلى الشعر العربي الحديث والمعاصر.

يقدّم المشروع المتن الشعري العربي كاملاً ومحقّقاً ومصنّفاً عروضياً وموضوعياً وشعورياً في **٢١ ملفّاً قياسياً جاهزاً** (`SQLite` و`Apache Parquet` و`JSONL` و`JSON` و`CSV` والنصّ الصريح)، مرفقةً بمخطّطات قواعد البيانات (`PostgreSQL` و`MySQL` و`SQLite` و`JSON Schema`)، ومواصفة `MLCommons Croissant` لمنصّات الأبحاث والذكاء الاصطناعي، ومكتبات قراءة وأدوات سطر أوامر بلا أيّ اعتماديات خارجية بلغات `Python` و`JavaScript / TypeScript` و`Dart`.

> <img src="assets/icons/sparkles.svg" width="16" height="16" alt="" /> &nbsp;**تصفّح وتجربة فورية داخل المستودع دون تحميل الحزمة الكاملة**
>
> تتوفّر الجداول المرجعية الكاملة للعصور والبحور والقوافي والأغراض والمختارات الـ١٦ وأطلس المشاعر وعيون الشعر في [`data/taxonomies/`](data/taxonomies/)، إلى جانب عيّنات منتقاة من ١٠٠ قصيدة مشكولة عبر العصور في [`samples/`](samples/) للتجربة الفورية.

---

<a id="stats"></a>

## <img src="assets/icons/bar-chart.svg" width="22" height="22" alt="" /> &nbsp;إحصاءات الموسوعة (`v2.0.0`)

<div align="center">

<p>
  <img src="assets/badges/stat-verses.png" width="95" height="22" alt="الأبيات: ٥٬٦٣٣٬٦٩٠" />
  <img src="assets/badges/stat-poems.png" width="96" height="22" alt="القصائد: ٣٣٩٬٧٣٣" />
  <img src="assets/badges/stat-poets.png" width="85" height="22" alt="الشعراء: ١٧٬٢٤٥" />
  <img src="assets/badges/stat-eras.png" width="87" height="22" alt="العصور: ١٣ عصراً" />
  <img src="assets/badges/stat-meters.png" width="82" height="22" alt="البحور: ٤٧ بحراً" />
  <img src="assets/badges/stat-collections.png" width="99" height="22" alt="المختارات: ١٦ مختارة" />
  <img src="assets/badges/stat-feelings.png" width="97" height="22" alt="المشاعر: ١٢٧ شعوراً" />
</p>

</div>

- <img src="assets/icons/scroll.svg" width="16" height="16" alt="" /> &nbsp;**٥٬٦٣٣٬٦٩٠ بيتاً شعرياً** — مفصولةً بدقّة إلى صدرٍ وعجز مع حفظ التشكيل والضبط الصرفي.
- <img src="assets/icons/book-open.svg" width="16" height="16" alt="" /> &nbsp;**٣٣٩٬٧٣٣ قصيدةً ومقطوعةً فريدة** — منقّحةً ومنزوعة التكرار ومصنّفةً حسب العصر والبحر والغرض والرويّ والنمط.
- <img src="assets/icons/feather.svg" width="16" height="16" alt="" /> &nbsp;**١٧٬٢٤٥ شاعراً وشاعرة** — مع التراجم والسير الذاتية والألقاب والتواريخ الهجرية والميلادية وإحصاءات الدواوين.
- <img src="assets/icons/compass.svg" width="16" height="16" alt="" /> &nbsp;**١٣ عصراً أدبياً · ٤٧ بحراً عروضياً · ٣٢ قافيةً ورويّاً · ١٠ أغراض شعرية** — بجداول علائقية وملفات `JSON` مستقلة.
- <img src="assets/icons/layers.svg" width="16" height="16" alt="" /> &nbsp;**١٦ مختارةً أدبيةً محقّقة** — تضمّ المعلّقات، وعيون القصيد، وروائع الحكمة، والغزل العذري، والمراثي الخالدة، والأندلسيات وغيرها.
- <img src="assets/icons/sparkles.svg" width="16" height="16" alt="" /> &nbsp;**أطلس المشاعر (١٢٧ شعوراً و٢٦٬٣٧٧ بيتاً مصنّفاً) + ١٧٢ من عيون الشعر** — شجرة وجدانية ثلاثية المستويات مربوطة مباشرةً بالأبيات ومعجم الجذور الشعورية.

---

<a id="formats"></a>

## <img src="assets/icons/download.svg" width="22" height="22" alt="" /> &nbsp;الصيغ القياسية والتحميل المباشر

جميع ملفات الإصدار **`v2.0.0`** متاحة للتحميل المباشر مع بصمات التحقّق `SHA-256` في [صفحة الإصدار الرسمي](https://github.com/Hzifa33/diwan-al-arab/releases/tag/v2.0.0) — اضغط على أيّ بطاقةٍ للتحميل الفوري:

<div align="center">

<p>
  <a href="https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/diwan-al-arab-plain.db.xz"><img src="assets/cards/fmt-sqlite.png" width="160" height="82" alt="SQLite القياسية (UTF-8 + FTS5)" /></a>
  <a href="https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/diwan-al-arab-compact.db.xz"><img src="assets/cards/fmt-sqlite-compact.png" width="160" height="82" alt="SQLite المحمولة فائقة الضغط" /></a>
  <a href="https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poems.parquet"><img src="assets/cards/fmt-parquet.png" width="160" height="82" alt="Apache Parquet" /></a>
  <a href="https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poems.jsonl.zst"><img src="assets/cards/fmt-jsonl.png" width="160" height="82" alt="JSONL المتدفّق" /></a>
  <br />
  <a href="https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poems-by-era-json.tar.zst"><img src="assets/cards/fmt-json.png" width="160" height="82" alt="JSON مقسّم بالعصور" /></a>
  <a href="https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poems.csv.zst"><img src="assets/cards/fmt-csv.png" width="160" height="82" alt="CSV ومخططات SQL" /></a>
  <a href="https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/collections.json"><img src="assets/cards/fmt-feelings.png" width="160" height="82" alt="المشاعر والمختارات الأدبية" /></a>
  <a href="https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/corpus-plain-text.txt.zst"><img src="assets/cards/fmt-text.png" width="160" height="82" alt="المتن النصّي الصريح" /></a>
</p>

</div>

<details>
<summary><img src="assets/icons/package.svg" width="16" height="16" alt="" /> &nbsp;<b>عرض القائمة الكاملة لملفات الإصدار (٢١ ملفاً)</b></summary>

- **قواعد بيانات SQLite:**
  - [`diwan-al-arab-plain.db.xz`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/diwan-al-arab-plain.db.xz) (`191.2 MB`) — نصّ `UTF-8` صريح بالكامل مع فهارس البحث الفوري `FTS5` وجداول المختارات والمشاعر.
  - [`diwan-al-arab-compact.db.xz`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/diwan-al-arab-compact.db.xz) (`134.6 MB`) — النسخة المحمولة فائقة الضغط بترميز البايت الواحد `arabic1b`.
- **ملفات JSONL المتدفّقة:**
  - [`poems.jsonl.zst`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poems.jsonl.zst) (`167.1 MB`) — القصائد الكاملة (سطر لكل قصيدة).
  - [`verses.jsonl.zst`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/verses.jsonl.zst) (`175.2 MB`) — ٥٫٦٣ مليون بيت (سطر لكل بيت).
  - [`poets.jsonl.gz`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poets.jsonl.gz) (`7.5 MB`) — الشعراء وسيرهم الذاتية.
  - [`feeling_verses.jsonl.gz`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/feeling_verses.jsonl.gz) (`1.7 MB`) — ٢٦٬٣٧٧ بيتاً مصنّفاً حسب المشاعر.
- **ملفات JSON المهيكلة:**
  - [`poems-by-era-json.tar.zst`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poems-by-era-json.tar.zst) (`162.6 MB`) — ١٣ ملفاً مستقلاً مقسّماً حسب العصر الأدبي.
  - [`poets.json.gz`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poets.json.gz) (`7.5 MB`) · [`collections.json`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/collections.json) (`240 KB`) · [`taxonomies.json`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/taxonomies.json) (`37 KB`) · [`featured_verses.json`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/featured_verses.json) (`80 KB`).
- **ملفات Apache Parquet العمودية:**
  - [`poems.parquet`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poems.parquet) (`162.7 MB`) · [`verses.parquet`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/verses.parquet) (`165.4 MB`) · [`poets.parquet`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poets.parquet) (`6.5 MB`) · [`feeling_verses.parquet`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/feeling_verses.parquet) (`1.0 MB`).
- **ملفات CSV الجاهزة لقواعد البيانات:**
  - [`poems.csv.zst`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poems.csv.zst) (`153.4 MB`) · [`verses.csv.zst`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/verses.csv.zst) (`161.2 MB`) · [`poets.csv.gz`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/poets.csv.gz) (`7.2 MB`) · [`feeling_verses.csv.gz`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/feeling_verses.csv.gz) (`1.5 MB`) · [`featured_verses.csv`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/featured_verses.csv) (`45 KB`).
- **المتن النصّي الصريح والبيانات الوصفية والتحقّق:**
  - [`corpus-plain-text.txt.zst`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/corpus-plain-text.txt.zst) (`149.0 MB`) · [`manifest.json`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/manifest.json) · [`croissant.json`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/croissant.json) · [`SHA256SUMS.txt`](https://github.com/Hzifa33/diwan-al-arab/releases/download/v2.0.0/SHA256SUMS.txt).

</details>

> <img src="assets/icons/book-open.svg" width="16" height="16" alt="" /> &nbsp;للتفاصيل وأوامر فكّ الضغط والتحقّق، راجع [دليل الصيغ](docs/FORMATS.md) ومواصفة [الترميز والتطبيع العربي](docs/ENCODING.md).

---

<a id="schema"></a>

## <img src="assets/icons/layers.svg" width="22" height="22" alt="" /> &nbsp;البنية العلائقية للبيانات

<div align="center">

<img src="assets/schema-diagram.png" alt="البنية العلائقية لموسوعة ديوان العرب" width="100%" />

</div>

<details>
<summary><img src="assets/icons/file-json.svg" width="16" height="16" alt="" /> &nbsp;<b>مثالٌ لبنية سجلّ القصيدة في JSON / JSONL</b></summary>

```json
{
  "id": 1024,
  "slug": "ala-qadr-ahl-al-azm",
  "title": "عَلى قَدرِ أَهلِ العَزمِ تَأتي العَزائِمُ",
  "poet_id": 15,
  "poet_name": "أبو الطيب المتنبي",
  "era_id": 5,
  "era_name": "العباسي",
  "meter_id": 1,
  "meter_name": "الطويل",
  "theme_name": "قصائد مدح",
  "rhyme_letter": "م",
  "verse_count": 46,
  "has_diacritics": true,
  "is_free_verse": false,
  "verses": [
    {
      "sadr": "عَلى قَدرِ أَهلِ العَزمِ تَأتي العَزائِمُ",
      "ajuz": "وَتَأتي عَلى قَدرِ الكِرامِ المَكارِمُ"
    }
  ]
}
```

</details>

---

<a id="usage"></a>

## <img src="assets/icons/code.svg" width="22" height="22" alt="" /> &nbsp;أمثلة الاستخدام السريع

### <img src="assets/icons/terminal.svg" width="17" height="17" alt="" /> &nbsp;التحميل المباشر وأداة سطر الأوامر (`CLI`)
```bash
# تجربة فورية على العيّنات المدمجة في المستودع دون تحميل أي ملف إضافي
python3 -m sdk.python.diwan_al_arab stats
python3 -m sdk.python.diwan_al_arab random
python3 -m sdk.python.diwan_al_arab search "الحب"

# تحميل قاعدة SQLite الكاملة وفك ضغطها
gh release download v2.0.0 -R Hzifa33/diwan-al-arab -p "diwan-al-arab-plain.db.xz" -D downloads/
xz -d downloads/diwan-al-arab-plain.db.xz
python3 -m sdk.python.diwan_al_arab --db downloads/diwan-al-arab-plain.db search "على قدر أهل العزم"
```

### <img src="assets/icons/code.svg" width="17" height="17" alt="" /> &nbsp;Python SDK (بحث نصّي فوري + مختارات + مشاعر)
```python
from sdk.python.diwan_al_arab import DiwanDB

with DiwanDB("downloads/diwan-al-arab-plain.db") as db:
    # بحث فوري غير حسّاس للتشكيل أو الهمزات عبر 5.63 مليون بيت
    for hit in db.search("على قدر أهل العزم", limit=5):
        poem = db.get_poem(hit["id"])
        print(hit["poet_name"], "—", hit["title"])
        print(poem["verses"][0]["sadr"], " ✦ ", poem["verses"][0]["ajuz"])

    # استعراض المختارات الأدبية الـ١٦ أو أبيات شعور معيّن من أطلس المشاعر
    for verse in db.get_feeling_verses("haneen", limit=3):
        print(verse["poet_name"], ":", verse["sadr"], "—", verse["ajuz"])
```

### <img src="assets/icons/zap.svg" width="17" height="17" alt="" /> &nbsp;تحليل الملايين في أجزاء من الثانية عبر DuckDB وParquet
```python
import duckdb

duckdb.sql("""
    SELECT era_name, COUNT(*) AS poems, SUM(verse_count) AS verses
    FROM 'downloads/poems.parquet'
    GROUP BY era_name
    ORDER BY verses DESC
""").show()
```

### <img src="assets/icons/database.svg" width="17" height="17" alt="" /> &nbsp;استيراد فوري إلى PostgreSQL وMongoDB وخادم Node.js REST API
```bash
# استيراد كامل الموسوعة بأمرٍ واحد إلى PostgreSQL أو MongoDB
./scripts/import_postgres.sh "postgresql://user:pass@localhost:5432/diwan_al_arab" ./downloads
./scripts/import_mongodb.sh "mongodb://localhost:27017/diwan_al_arab" ./downloads

# تشغيل خادم واجهة برمجية REST API جاهز فوراً
node examples/node_poetry_api.mjs
```

---

<a id="workflow"></a>

## <img src="assets/icons/workflow.svg" width="22" height="22" alt="" /> &nbsp;منظومة الأتمتة وهيكل المستودع

<div align="center">

<img src="assets/formats-showcase.png" alt="منظومة التحويل الآلي متعدد الصيغ في ديوان العرب" width="100%" />

</div>

<details>
<summary><img src="assets/icons/folder.svg" width="16" height="16" alt="" /> &nbsp;<b>هيكل المستودع والأدوات</b></summary>

- **`.github/workflows/`** — أتمتة تحويل الموسوعة وفحص سلامتها ونشر الإصدارات، واختبار المكتبات والمخطّطات آلياً.
- **`sdk/`** — مكتبات قراءة وتطبيع وفكّ ترميز جاهزة بلا اعتماديات بلغات `Python` (مع أداة `CLI`) و`JavaScript / TypeScript` و`Dart`.
- **`schemas/`** — مخطّطات قواعد البيانات `SQLite` و`PostgreSQL` و`MySQL`، وتعريفات `JSON Schema` للقصيدة والشاعر والبيت وأبيات المشاعر.
- **`scripts/`** — محرّك التصدير المتدفّق متعدّد الصيغ، وفاحص الجودة `QA`، ومولّد الهوية البصرية، وسكربتا الاستيراد لـ `PostgreSQL` و`MongoDB`.
- **`examples/`** — أمثلة عملية جاهزة لـ `DuckDB` و`Hugging Face Datasets` وخادم `Node.js REST API` وكتاب استعلامات `SQL`.
- **`data/` و`samples/`** — الجداول المرجعية الكاملة، وملفّا `manifest.json` و`croissant.json`، وعيّنات حقيقية للتجربة المباشرة.

</details>

---

## <img src="assets/icons/shield.svg" width="22" height="22" alt="" /> &nbsp;الترخيص والإسناد الأكاديمي

<div align="center">

الأدوات والمكتبات والمخطّطات مرخّصة تحت رخصة **[MIT](LICENSE)** المفتوحة — ولإرشادات الإسناد الأكاديمي (`BibTeX` / `CFF` / `Croissant`) وحقوق النصوص راجع **[إشعار البيانات](DATA_NOTICE.md)** وملفّ **[`CITATION.cff`](CITATION.cff)**.

صُمِّم وطُوِّر مشروع **ديوان العرب** لخدمة الضاد والباحثين والمطوّرين حول العالم بواسطة **[hzifa33](https://hzifa33.com)**

<p>
  <a href="https://github.com/Hzifa33/diwan-al-arab/releases/tag/v2.0.0"><img src="assets/badges/footer-release.png" width="108" height="22" alt="إصدار الديوان — v2.0.0" /></a>
  <a href="LICENSE"><img src="assets/badges/footer-license.png" width="106" height="22" alt="الترخيص المفتوح — MIT" /></a>
  <a href="https://hzifa33.com"><img src="assets/badges/footer-dev.png" width="129" height="22" alt="تطوير وإشراف — hzifa33.com" /></a>
</p>

</div>

</div>
