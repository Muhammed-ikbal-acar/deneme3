from playwright.sync_api import expect, sync_playwright

ADRES = "http://127.0.0.1:5000"


def test_ana_sayfa():
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(ADRES)
        expect(sayfa).to_have_title("Kütüphane")
        expect(sayfa.get_by_role("heading", name="Kitaplar")).to_be_visible()
        tarayici.close()

def test_kitap_ekle_baglantisi():
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(ADRES)
        sayfa.get_by_role("link", name="Kitap ekle", exact=True).click()
        expect(sayfa).to_have_url(ADRES + "/yeni")
        expect(sayfa.get_by_role("button", name="Kaydet")).to_be_visible()
        tarayici.close()

def test_formla_kitap_ekle():
    with sync_playwright() as p:
        tarayici = p.chromium.launch(headless=False,slow_mo=500)
        sayfa = tarayici.new_page()
        sayfa.goto(ADRES + "/yeni")
        sayfa.get_by_label("Başlık").fill("Huzur")
        sayfa.get_by_label("Yazar").fill("Tanpınar")
        sayfa.get_by_role("button", name="Kaydet").click()
        expect(sayfa.get_by_role("heading", name="Huzur")).to_be_visible()
        expect(sayfa.get_by_text("Tanpınar")).to_be_visible()
        tarayici.close()


def test_basliksiz_form_hata_gosterir():
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(ADRES + "/yeni")
        sayfa.get_by_label("Yazar").fill("Tanpınar")
        sayfa.get_by_role("button", name="Kaydet").click()
        expect(sayfa.get_by_text("Başlık zorunlu.")).to_be_visible()
        expect(sayfa.get_by_label("Yazar")).to_have_value("Tanpınar")
        tarayici.close()