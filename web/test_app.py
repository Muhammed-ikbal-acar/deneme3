from app import app, verileri_sifirla

app.config["VERITABANI"] = "test.db"
verileri_sifirla()


def test_kitap_ekle():
    verileri_sifirla()
    client = app.test_client()
    kitap = {"baslik": "Beyaz Kale", "yazar": "Orhan Pamuk", "yil": 1985}
    yanit = client.post("/kitaplar", json=kitap)
    assert yanit.status_code == 201
    assert yanit.get_json()["id"] == 4


def test_kitap_listesi():
    verileri_sifirla()
    client = app.test_client()
    yanit = client.get("/kitaplar")
    assert yanit.status_code == 200
    assert len(yanit.get_json()) == 3


def test_kitap_getir():
    verileri_sifirla()
    client = app.test_client()
    yanit = client.get("/kitaplar/2")
    assert yanit.status_code == 200
    assert yanit.get_json()["baslik"] == "Tutunamayanlar"


def test_olmayan_kitap_404():
    verileri_sifirla()
    client = app.test_client()
    yanit = client.get("/kitaplar/99")
    assert yanit.status_code == 404
    assert yanit.get_json() == {"hata": "kitap bulunamadı"}

def test_ana_sayfa():
    client = app.test_client()
    html = client.get("/").get_data(as_text=True)
    assert "Tutunamayanlar" in html


def test_kitap_guncelle():
    client = app.test_client()
    yanit = client.post("/kitaplar", json={"baslik": "Eski Başlık"})
    kitap_id = yanit.get_json()["id"]
    yeni = {"baslik": "Yeni Başlık", "yazar": "Ayşe", "yil": 2001}
    yanit = client.put(f"/kitaplar/{kitap_id}", json=yeni)
    assert yanit.status_code == 200
    assert client.get(f"/kitaplar/{kitap_id}").get_json()["baslik"] == "Yeni Başlık"


def test_basliksiz_guncelleme_400():
    client = app.test_client()
    yanit = client.post("/kitaplar", json={"baslik": "Bir Kitap"})
    kitap_id = yanit.get_json()["id"]
    yanit = client.put(f"/kitaplar/{kitap_id}", json={"yazar": "Ayşe"})
    assert yanit.status_code == 400
    assert client.get(f"/kitaplar/{kitap_id}").get_json()["baslik"] == "Bir Kitap"


def test_olmayan_kitabi_guncellemek_404():
    client = app.test_client()
    yanit = client.put("/kitaplar/9999", json={"baslik": "Yok"})
    assert yanit.status_code == 404


def test_kitap_sil():
    client = app.test_client()
    yanit = client.post("/kitaplar", json={"baslik": "Silinecek"})
    kitap_id = yanit.get_json()["id"]
    yanit = client.delete(f"/kitaplar/{kitap_id}")
    assert yanit.status_code == 200
    assert client.get(f"/kitaplar/{kitap_id}").status_code == 404


def test_olmayan_kitabi_silmek_404():
    client = app.test_client()
    yanit = client.delete("/kitaplar/9999")
    assert yanit.status_code == 404
