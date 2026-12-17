import os
import sqlite3

from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)
app.json.ensure_ascii = False
app.json.sort_keys = False
app.config["VERITABANI"] = "kutuphane.db"

BASLANGIC_KITAPLARI = [
    ("Kürk Mantolu Madonna", "Sabahattin Ali", 1943),
    ("Tutunamayanlar", "Oğuz Atay", 1972),
    ("Kuyucaklı Yusuf", "Sabahattin Ali", 1937),
]


def baglan():
    baglanti = sqlite3.connect(app.config["VERITABANI"])
    baglanti.row_factory = sqlite3.Row
    return baglanti


def verileri_sifirla():
    baglanti = baglan()
    baglanti.execute("DROP TABLE IF EXISTS kitaplar")
    baglanti.execute(
        "CREATE TABLE kitaplar"
        " (id INTEGER PRIMARY KEY, baslik TEXT, yazar TEXT, yil INTEGER)"
    )
    for kitap in BASLANGIC_KITAPLARI:
        baglanti.execute(
            "INSERT INTO kitaplar (baslik, yazar, yil) VALUES (?, ?, ?)", kitap
        )
    baglanti.commit()
    baglanti.close()


def tum_kitaplar():
    baglanti = baglan()
    satirlar = baglanti.execute("SELECT * FROM kitaplar ORDER BY id").fetchall()
    baglanti.close()
    sonuc = []
    for satir in satirlar:
        sonuc.append(dict(satir))
    return sonuc


def kitap_bul(kitap_id):
    baglanti = baglan()
    satir = baglanti.execute(
        "SELECT * FROM kitaplar WHERE id = ?", (kitap_id,)
    ).fetchone()
    baglanti.close()
    if satir is None:
        return None
    return dict(satir)


@app.get("/kitaplar")
def kitap_listesi():
    return tum_kitaplar()


@app.get("/kitaplar/<int:kitap_id>")
def kitap_getir(kitap_id):
    kitap = kitap_bul(kitap_id)
    if kitap is None:
        return {"hata": "kitap bulunamadı"}, 404
    return kitap


@app.post("/kitaplar")
def kitap_ekle():
    veri = request.get_json(silent=True)
    if not veri or not veri.get("baslik"):
        return {"hata": "baslik zorunlu"}, 400
    baglanti = baglan()
    imlec = baglanti.execute(
        "INSERT INTO kitaplar (baslik, yazar, yil) VALUES (?, ?, ?)",
        (veri["baslik"], veri.get("yazar", ""), veri.get("yil")),
    )
    baglanti.commit()
    yeni_id = imlec.lastrowid
    baglanti.close()
    return kitap_bul(yeni_id), 201


@app.put("/kitaplar/<int:kitap_id>")
def kitap_guncelle(kitap_id):
    if kitap_bul(kitap_id) is None:
        return {"hata": "kitap bulunamadı"}, 404
    veri = request.get_json(silent=True)
    if not veri or not veri.get("baslik"):
        return {"hata": "baslik zorunlu"}, 400
    baglanti = baglan()
    baglanti.execute(
        "UPDATE kitaplar SET baslik = ?, yazar = ?, yil = ? WHERE id = ?",
        (veri["baslik"], veri.get("yazar", ""), veri.get("yil"), kitap_id),
    )
    baglanti.commit()
    baglanti.close()
    return kitap_bul(kitap_id)


@app.delete("/kitaplar/<int:kitap_id>")
def kitap_sil(kitap_id):
    if kitap_bul(kitap_id) is None:
        return {"hata": "kitap bulunamadı"}, 404
    baglanti = baglan()
    baglanti.execute("DELETE FROM kitaplar WHERE id = ?", (kitap_id,))
    baglanti.commit()
    baglanti.close()
    return {"mesaj": "kitap silindi"}


@app.get("/")
def ana_sayfa():
    return render_template("kitaplar.html", kitaplar=tum_kitaplar())


@app.get("/kitap/<int:kitap_id>")
def kitap_sayfasi(kitap_id):
    kitap = kitap_bul(kitap_id)
    if kitap is None:
        return render_template("bulunamadi.html"), 404
    return render_template("kitap.html", kitap=kitap)


@app.get("/yeni")
def yeni_kitap_formu():
    return render_template("yeni.html")


@app.post("/yeni")
def yeni_kitap_kaydet():
    baslik = request.form.get("baslik", "").strip()
    yazar = request.form.get("yazar", "").strip()
    if not baslik:
        return render_template("yeni.html", hata="Başlık zorunlu.", yazar=yazar), 400
    baglanti = baglan()
    imlec = baglanti.execute(
        "INSERT INTO kitaplar (baslik, yazar) VALUES (?, ?)", (baslik, yazar)
    )
    baglanti.commit()
    yeni_id = imlec.lastrowid
    baglanti.close()
    return redirect(url_for("kitap_sayfasi", kitap_id=yeni_id))


if __name__ == "__main__":
    if not os.path.exists(app.config["VERITABANI"]):
        verileri_sifirla()
    app.run(debug=True)