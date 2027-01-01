"""The quiet info page (about/): accessibility, disclosure, privacy, rights. His request, 1.1.2027: small, out of the way, one short page.
CONTACT: an address he chose to publish. Empty = the contact section is left out."""
CONTACT = "moneymind.9669@gmail.com"
CHECKED = "1 בינואר 2027"

CSS = """
body{margin:0;background:var(--bg);color:var(--ink);font:400 17px/1.65 Heebo,system-ui,sans-serif}
:root{--bg:light-dark(#fff,#0b0e13);--ink:light-dark(#14171f,#e9ebf0);--mut:light-dark(#4d5463,#b4bac5);--line:light-dark(#dfe2ea,#252b36);--gold:light-dark(#7a5300,#e6b84c)}
main{max-width:680px;margin:0 auto;padding:26px 18px 12px}
h1{font:700 27px/1.25 Rubik,system-ui,sans-serif;margin:0 0 6px}
h2{font:600 19px/1.35 Rubik,system-ui,sans-serif;margin:0 0 6px}
section{border-top:1px solid var(--line);padding:18px 0;scroll-margin-top:70px}
.lead{color:var(--mut);margin:0 0 20px}
p{margin:0 0 9px}ul{margin:0;padding-inline-start:20px}li{margin:0 0 6px}
main a{color:var(--gold);text-underline-offset:3px;display:inline-block;padding:3px 0}
:focus-visible{outline:3px solid var(--gold);outline-offset:3px;border-radius:4px}
"""


def body():
    contact = (f'<section id="contact"><h2>יצירת קשר</h2><p>נתקלתם בבעיית נגישות, בטעות או בשאלה על זכויות? כתבו אל '
               f'<a href="mailto:{CONTACT}"><bdi>{CONTACT}</bdi></a>.</p></section>') if CONTACT else ""
    return f"""<main id="main">
<h1>נגישות ומידע</h1>
<p class="lead">MONEY MIND הוא אתר סיכומים על שוק ההון, בחינם, בלי הרשמה ובלי פרסומות.</p>
<section id="accessibility"><h2>נגישות</h2>
<p>האתר נבנה כדי שיהיה נוח לכל אחד. אנחנו שואפים לעמוד בקווים של תקן ישראלי <bdi>5568</bdi> ברמה <bdi>AA</bdi>.</p>
<ul>
<li>אפשר לעבור בין כפתורים וקישורים עם המקלדת.</li>
<li>אפשר להגדיל את הטקסט דרך הדפדפן.</li>
<li>יש תצוגה כהה ותצוגה בהירה, עם ניגודיות שנבדקה בשתיהן.</li>
<li>מי שביקש במכשיר שלו פחות תנועה יראה פחות אנימציות.</li>
</ul>
<p style="margin-top:9px">בדקנו את האתר ב־{CHECKED}, בכלי אוטומטי ובמעבר עם מקלדת. זו לא בדיקה של מורשה נגישות. ייתכן שחלקים עדיין לא נגישים במלואם, בעיקר הגרפים והגלובוס בדף הבית.</p></section>
<section id="disclosure"><h2>גילוי נאות</h2>
<ul>
<li>התוכן הוא סקירה כללית. הוא לא ייעוץ השקעות ולא המלצה לקנות, למכור או להחזיק.</li>
<li>הוא לא תחליף לייעוץ שמתחשב בנתונים ובצרכים של כל אדם.</li>
<li>ייתכן שלבעל האתר יש החזקות בניירות ערך שמוזכרים כאן, והן יכולות להשתנות בכל זמן.</li>
<li>הסיכומים נכתבים בעזרת <bdi>AI</bdi> על בסיס מקורות גלויים. ייתכנו טעויות, ומחירים נכונים לשעה שכתובה לידם.</li>
</ul></section>
<section id="privacy"><h2>פרטיות</h2>
<p>האתר לא מבקש פרטים אישיים ולא משתמש בעוגיות מעקב. העדפות תצוגה, כמו כהה או בהיר, נשמרות רק בדפדפן שלכם.</p>
<p>האתר מאוחסן ב־<bdi>GitHub</bdi>, ששומרת כתובות <bdi>IP</bdi> של מבקרים לצורכי אבטחה. <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">מדיניות הפרטיות של <bdi>GitHub</bdi></a></p></section>
<section id="rights"><h2>מקורות וזכויות</h2>
<p>הסיכומים כתובים במילים שלנו, עם קישור למקורות. שמות וסימני מסחר שייכים לבעליהם.</p></section>
{contact}</main>"""
