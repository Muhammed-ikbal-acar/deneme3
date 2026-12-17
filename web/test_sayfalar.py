from app import app, verileri_sifirla

app.config["VERITABANI"] = "test.db"
verileri_sifirla()


def test_ana_sayfa_kitaplari_listeler():
    client = app.test_client()
    yanit = client.get("/")
    assert yanit.status_code == 200
    html = yanit.get_data(as_text=True)
    assert "Tutunamayanlar" in html
    assert "Kürk Mantolu Madonna" in html


def test_kitap_sayfasi():
    client = app.test_client()
    yanit = client.get("/kitap/2")
    assert yanit.status_code == 200
    assert "<h1>Tutunamayanlar</h1>" in yanit.get_data(as_text=True)


def test_olmayan_kitap_sayfasi_404():
    client = app.test_client()
    yanit = client.get("/kitap/99")
    assert yanit.status_code == 404
    assert "Kitap bulunamadı" in yanit.get_data(as_text=True)


def test_basliktaki_html_kacislanir():
    client = app.test_client()
    yanit = client.post("/kitaplar", json={"baslik": "<script>alert(1)</script>"})
    kitap_id = yanit.get_json()["id"]
    html = client.get(f"/kitap/{kitap_id}").get_data(as_text=True)
    assert "<script>" not in html
    assert "&lt;script&gt;" in html


def test_sayfalar_ortak_iskeleti_kullanir():
    client = app.test_client()
    for adres in ["/", "/kitap/2", "/yeni"]:
        html = client.get(adres).get_data(as_text=True)
        assert "Kitap ekle</a>" in html
        assert "/static/stil.css" in html


def test_stil_dosyasi_sunuluyor():
    client = app.test_client()
    yanit = client.get("/static/stil.css")
    assert yanit.status_code == 200
    assert yanit.content_type.startswith("text/css")


def test_form_sayfasi():
    client = app.test_client()
    yanit = client.get("/yeni")
    assert yanit.status_code == 200
    assert '<input name="baslik">' in yanit.get_data(as_text=True)


def test_formla_kitap_ekle():
    client = app.test_client()
    form = {"baslik": "Saatleri Ayarlama Enstitüsü", "yazar": "Tanpınar"}
    yanit = client.post("/yeni", data=form)
    assert yanit.status_code == 302
    assert yanit.headers["Location"].startswith("/kitap/")


def test_formdan_sonra_kitap_sayfasi_acilir():
    client = app.test_client()
    form = {"baslik": "Huzur", "yazar": "Tanpınar"}
    yanit = client.post("/yeni", data=form, follow_redirects=True)
    assert yanit.status_code == 200
    assert "<h1>Huzur</h1>" in yanit.get_data(as_text=True)


def test_basliksiz_form_400():
    client = app.test_client()
    yanit = client.post("/yeni", data={"baslik": "", "yazar": "Tanpınar"})
    assert yanit.status_code == 400
    html = yanit.get_data(as_text=True)
    assert "Başlık zorunlu." in html
    assert 'value="Tanpınar"' in html
