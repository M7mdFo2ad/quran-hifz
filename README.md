# تحفيظ القرآن

صفحة تساعد الأطفال على حفظ القرآن: يسمع الآية من الشيخ محمود خليل الحصري (المصحف المعلّم)، يسجّل صوته ويسمعه، وبعدها يسمّع من حفظه والآيات مغطاة.

- تسجيلات الطفل وتقدّمه بيفضلوا على جهازه، ومفيش حاجة بتتبعت.
- للاستخدام الشخصي غير التجاري.
- الموجود: القرآن كاملًا، ١١٤ سورة.

`index.html` الصفحة، `data/` النص، `audio/` التسجيلات، `tools/` برامج تجهيز سور جديدة.

المصادر: النص من `quran-json`، التسجيلات من مستودع `Raf0707/q7h_husary_muallim`، أرقام الصفحات من `fawazahmed0/quran-api`، والخط Amiri Quran (رخصته في `fonts/`).

## «راجع»: checking what he already knows

Review mode covers the page, listens while he recites from any verse on, and marks what to go over: orange for a wrong, missing or skipped word, yellow for an unclear one. It runs in the browser with the speech engine in `tilawa/` (see its README); `tilawa/review.js` turns the engine's events into marks.
