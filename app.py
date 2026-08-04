from flask import Flask, render_template, request, send_file
from calculator import su_ihtiyaci, enerji_tuketimi, tasarruf_hesapla
from data import BITKILER, ILLER, TOPRAKLAR, SULAMA
from reportlab.pdfgen import canvas
import sqlite3
app = Flask(__name__)
# Veritabanı oluştur
conn = sqlite3.connect("optifarm.db", check_same_thread=False)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS hesaplamalar(

id INTEGER PRIMARY KEY AUTOINCREMENT,

bitki TEXT,
il TEXT,
toprak TEXT,
sulama TEXT,
mevsim TEXT,

su REAL,
enerji REAL,
tasarruf REAL

)
""")

conn.commit()

# PDF oluşturma
def pdf_olustur(bitki, il, toprak, sulama, su, enerji, tasarruf):

    dosya = "OptiFarm_Rapor.pdf"

    c = canvas.Canvas(dosya)

    c.setFont("Helvetica-Bold", 18)
    c.drawString(150, 800, "OptiFarm Sulama Raporu")

    c.setFont("Helvetica", 12)

    c.drawString(60, 760, f"Bitki : {bitki}")
    c.drawString(60, 740, f"İl : {il}")
    c.drawString(60, 720, f"Toprak : {toprak}")
    c.drawString(60, 700, f"Sulama : {sulama}")

    c.drawString(60, 660, f"Su İhtiyacı : {su} m3")
    c.drawString(60, 640, f"Enerji Tüketimi : {enerji} kWh")
    c.drawString(60, 620, f"Tahmini Tasarruf : %{tasarruf}")

    c.save()

    return dosya


@app.route("/", methods=["GET", "POST"])
def index():

    if request.method == "POST":

        # Form verileri
        alan = float(request.form["alan"])

        bitki_adi = request.form["bitki"]
        il_adi = request.form["iklim"]
        toprak_adi = request.form["toprak"]
        sulama_adi = request.form["verim"]
        mevsim = request.form["mevsim"]
        # Katsayılar
        kc = BITKILER[bitki_adi]["kc"]
        eto = ILLER[il_adi]["eto"]
        toprak = TOPRAKLAR[toprak_adi]
        verim = SULAMA[sulama_adi]

        # Su ihtiyacı
        su = su_ihtiyaci(alan, kc, eto, toprak)
# Mevsime göre su ihtiyacını düzenle
        if mevsim == "Yaz":
         su *= 1.20

        elif mevsim == "Sonbahar":
         su *= 0.90

        elif mevsim == "Kis":
         su *= 0.70

# İlkbahar için değişiklik yapılmaz
        # Sulama sistemine göre mevcut su tüketimi
        if sulama_adi == "Salma":
            mevcut_su = su * 1.60
        elif sulama_adi == "Yagmurlama":
            mevcut_su = su * 1.30
        else:
            mevcut_su = su * 1.10

        # Enerji tüketimi
        enerji = enerji_tuketimi(su, verim)

        if sulama_adi == "Salma":
            enerji *= 1.20
        elif sulama_adi == "Yagmurlama":
            enerji *= 1.05
        else:
            enerji *= 0.90

        # Tasarruf
        tasarruf = tasarruf_hesapla(mevcut_su, su)

# Tahmini maliyet hesabı

        su_fiyati = 2.0      # ₺ / m³
        elektrik_fiyati = 4.5  # ₺ / kWh

        su_maliyeti = su * su_fiyati
        enerji_maliyeti = enerji * elektrik_fiyati

        toplam_maliyet = su_maliyeti + enerji_maliyeti

# Verimlilik puanı

        puan = 100

        if sulama_adi == "Salma":
         puan -= 30
        elif sulama_adi == "Yagmurlama":
         puan -= 15

        if toprak_adi == "Kumlu":
         puan -= 10
        elif toprak_adi == "Killi":
         puan -= 5

        if il_adi == "Sanliurfa":
         puan -= 10
        elif il_adi == "Konya":
         puan -= 5

        puan = max(0, min(100, puan))

        # Mevcut sistem enerji tüketimi
        mevcut_enerji = enerji_tuketimi(mevcut_su, verim)


# Karşılaştırma için değerler
        mevcut_su = round(mevcut_su, 2)
        mevcut_enerji = round(mevcut_enerji, 2)

        # ==========================
        # Akıllı öneriler
        # ==========================

        oneriler = []

        if bitki_adi == "Misir":
            oneriler.append("🌽 Mısır yüksek su tüketen bir bitkidir.")
            oneriler.append("Toprak nemini düzenli kontrol etmeniz önerilir.")

        elif bitki_adi == "Bugday":
            oneriler.append("🌾 Buğday orta düzeyde su tüketen bir bitkidir.")
            oneriler.append("Yağışlı günlerde sulama ertelenebilir.")

        elif bitki_adi == "Arpa":
            oneriler.append("🌱 Arpa kuraklığa dayanıklı bir bitkidir.")

        elif bitki_adi == "Aycicegi":
            oneriler.append("🌻 Çiçeklenme döneminde düzenli sulama önerilir.")

        if il_adi == "Konya":
            oneriler.append("☀️ Konya'da sabah erken saatlerde sulama önerilir.")

        elif il_adi == "Adana":
            oneriler.append("🌡️ Adana'da sıcak günlerde sulama sıklığı artırılabilir.")

        elif il_adi == "Samsun":
            oneriler.append("🌧️ Yağış tahminleri takip edilerek sulama planlanmalıdır.")

        if toprak_adi == "Kumlu":
            oneriler.append("🏖️ Kumlu toprakta daha sık fakat az miktarda sulama önerilir.")

        elif toprak_adi == "Tinli":
            oneriler.append("🌱 Tınlı toprak suyu dengeli tuttuğu için idealdir.")

        elif toprak_adi == "Killi":
            oneriler.append("🟤 Killi toprak suyu uzun süre tuttuğundan aşırı sulamadan kaçınılmalıdır.")

        if sulama_adi == "Salma":
            oneriler.append("💧 Damla sulama yöntemi daha fazla su tasarrufu sağlayabilir.")

        elif sulama_adi == "Yagmurlama":
            oneriler.append("🚿 Rüzgarlı havalarda yağmurlama sulama önerilmez.")

        elif sulama_adi == "Damla":
            oneriler.append("✅ Damla sulama en verimli sulama yöntemlerinden biridir.")

        if tasarruf >= 30:
            oneriler.append("🌿 Seçilen sistem yüksek su tasarrufu sağlamaktadır.")
        else:
            oneriler.append("📈 Daha verimli bir sulama sistemi seçilebilir.")
# Mevsime göre tavsiye
        if mevsim == "Yaz":
         oneriler.append("☀️ Sabah erken veya akşam saatlerinde sulama yapılması önerilir.")

        elif mevsim == "Ilkbahar":
         oneriler.append("🌸 Bitki gelişimi için düzenli sulama yapılmalıdır.")

        elif mevsim == "Sonbahar":
         oneriler.append("🍂 Yağış ihtimali takip edilerek sulama planlanmalıdır.")

        elif mevsim == "Kis":
         oneriler.append("❄️ Düşük sıcaklık nedeniyle sulama miktarı azaltılmalıdır.")
        # ==========================
        # Haftalık plan
        # ==========================

        if bitki_adi == "Misir":
            haftalik_plan = [
                "Pazartesi - Sulama",
                "Salı - Kontrol",
                "Çarşamba - Sulama",
                "Perşembe - Dinlenme",
                "Cuma - Sulama",
                "Cumartesi - Kontrol",
                "Pazar - Dinlenme"
            ]

        elif bitki_adi == "Bugday":
            haftalik_plan = [
                "Pazartesi - Sulama",
                "Salı - Dinlenme",
                "Çarşamba - Kontrol",
                "Perşembe - Sulama",
                "Cuma - Dinlenme",
                "Cumartesi - Kontrol",
                "Pazar - Dinlenme"
            ]

        else:
            haftalik_plan = [
                "Pazartesi - Kontrol",
                "Salı - Sulama",
                "Çarşamba - Dinlenme",
                "Perşembe - Kontrol",
                "Cuma - Sulama",
                "Cumartesi - Dinlenme",
                "Pazar - Kontrol"
            ]
# Veritabanına kaydet
        cursor.execute("""
        INSERT INTO hesaplamalar
        (bitki, il, toprak, sulama, mevsim, su, enerji, tasarruf)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
""", (
    bitki_adi,
    il_adi,
    toprak_adi,
    sulama_adi,
    mevsim,
    round(su, 2),
    round(enerji, 2),
    round(tasarruf, 2)
        ))

        conn.commit()
        return render_template(
    "result.html",
    alan=alan,
    bitki=bitki_adi.replace("_", " "),
    il=il_adi,
    toprak=toprak_adi,
    sulama=sulama_adi,
    mevsim=mevsim,
    su=round(su, 2),
    enerji=round(enerji, 2),
    tasarruf=round(tasarruf, 2),

    mevcut_su=mevcut_su,
    mevcut_enerji=mevcut_enerji,
    puan=puan,

    su_maliyeti=round(su_maliyeti, 2),
    enerji_maliyeti=round(enerji_maliyeti, 2),
    toplam_maliyet=round(toplam_maliyet, 2),

    oneriler=oneriler,
    haftalik_plan=haftalik_plan
)

    return render_template("index.html")


@app.route("/pdf", methods=["POST"])
def pdf():

    bitki = request.form["bitki"]
    il = request.form["il"]
    toprak = request.form["toprak"]
    sulama = request.form["sulama"]
    su = request.form["su"]
    enerji = request.form["enerji"]
    tasarruf = request.form["tasarruf"]

    dosya = pdf_olustur(
        bitki,
        il,
        toprak,
        sulama,
        su,
        enerji,
        tasarruf
    )

    return send_file(dosya, as_attachment=True)

@app.route("/gecmis")
def gecmis():

    cursor.execute("""
    SELECT bitki, il, mevsim, su, enerji, tasarruf
    FROM hesaplamalar
    ORDER BY id DESC
    """)

    veriler = cursor.fetchall()

    return render_template(
        "gecmis.html",
        veriler=veriler
    )
if __name__ == "__main__":
    app.run(debug=True)