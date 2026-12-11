"""
KARA KUTU TESTLERİ — hedef: Student_Grade_Management_System_fixed.py

Uygulamanın yazılı bir gereksinim belgesi yoktur. Gereksinimler, dersteki
"Kara kutu testi uygulama" föyündeki kurallardan ve README'deki özelliklerden
türetilmiştir:

  G1  Not 0-100 arasında bir tam sayı olmalıdır.              (föy G1)
  G3  Negatif, 100'den büyük veya tam sayı olmayan not reddedilmelidir. (föy G3)
  G4  Öğrenci adı boş bırakılamaz.                            (föy G4, numara yerine ad)
  G7  Menü seçimi 1-9 arasında olmalı, dışındaki değerde uyarı verilmelidir.
  G8  Aynı isimle ikinci kayıt açılmamalıdır; güncelleme/silme yalnızca var olan
      öğrenci için yapılmalıdır.
  G9  Liste boşken ortalama / en yüksek not istenirse uyarı verilmelidir.

Föydeki G2 (başarı durumu), G5 (giriş) ve G6 (yetkilendirme) uygulamada bulunmayan
özellikler olduğundan kapsam dışıdır.

xfail(strict=True): programın şu an gereksinime AYKIRI davrandığı durumlar
(bulgu B3, B4). Hata düzeltilirse test XPASS verir ve strict olduğu için kırmızıya
döner; o zaman işaret kaldırılır.
"""

import subprocess
import sys

import pytest

SCRIPT = "Student_Grade_Management_System_fixed.py"


def run_app(inputs: str):
    return subprocess.run(
        [sys.executable, SCRIPT],
        input=inputs,
        text=True,
        capture_output=True,
        timeout=5
    )


# ===========================================================================
# 1) EŞDEĞER ARALIK (DENKLİK SINIFI) TESTİ — not girişi (G1, G3)
#    Geçerli sınıf : 0..100 tam sayı                     -> temsilci 50
#    Geçersiz sınıf: < 0                                 -> temsilci -20
#    Geçersiz sınıf: > 100                               -> temsilci 250
#    Geçersiz sınıf: harf / ondalık / boş / özel işaret  -> abc, 90.5, "", #
# ===========================================================================

def test_ea_gecerli_sinif_temsilcisi_50():
    """EA-1: geçerli sınıf temsilcisi (50) kabul edilir."""
    result = run_app("1\nAli\n50\n4\n9\n")
    assert "Ali : 50" in result.stdout


@pytest.mark.xfail(strict=True, reason="B3: notta 0..100 aralık kontrolü yok (G1/G3)")
@pytest.mark.parametrize("grade", [-20, 250])
def test_ea_gecersiz_sinif_aralik_disi(grade):
    """EA-2, EA-3: aralık dışı sınıflar reddedilmeli; program kabul ediyor."""
    result = run_app(f"1\nAli\n{grade}\n4\n9\n")
    assert f"Ali : {grade}" not in result.stdout


@pytest.mark.parametrize("girdi", ["abc", "90.5", "", "#"])
def test_ea_gecersiz_sinif_sayi_degil(girdi):
    """EA-4..7: sayı olmayan girdiler reddedilir, not tekrar sorulur (G3)."""
    result = run_app(f"1\nAli\n{girdi}\n90\n4\n9\n")
    assert result.returncode == 0
    assert "Please enter a valid number!" in result.stdout
    assert "Ali : 90" in result.stdout


@pytest.mark.xfail(strict=True, reason="B4: boş isim kontrolü yok (G4)")
def test_ea_bos_isim_reddedilmeli():
    """EA-8: boş isim geçersiz sınıf; program '' adlı öğrenci ekliyor."""
    result = run_app("1\n\n50\n4\n9\n")
    assert "Added  with a 50" not in result.stdout


@pytest.mark.parametrize("secim,beklenen", [
    ("name", "Students sorted by name:"),
    (" GRADE ", "Students sorted by grades:"),
    ("yas", "Invalid choice"),
])
def test_ea_siralama_secimi(secim, beklenen):
    """EA-9..11: sıralama seçiminde geçerli (name/grade) ve geçersiz sınıf."""
    result = run_app(f"1\nAli\n90\n6\n{secim}\n9\n")
    assert beklenen in result.stdout


# ===========================================================================
# 2) SINIR DEĞER ANALİZİ — SD-1, SD, SD+1
# ===========================================================================

# 2a) Not, 0..100 (G1)
@pytest.mark.parametrize("grade", [0, 1, 99, 100])
def test_sda_not_gecerli_sinirlar(grade):
    """SDA: alt sınır (0), 0+1, 100-1, üst sınır (100) kabul edilir."""
    result = run_app(f"1\nAli\n{grade}\n4\n9\n")
    assert f"Ali : {grade}" in result.stdout


@pytest.mark.xfail(strict=True, reason="B3: notta 0..100 aralık kontrolü yok (G1)")
@pytest.mark.parametrize("grade", [-1, 101])
def test_sda_not_sinir_disi(grade):
    """SDA: 0-1 (-1) ve 100+1 (101) reddedilmeli; program kabul ediyor."""
    result = run_app(f"1\nAli\n{grade}\n4\n9\n")
    assert f"Ali : {grade}" not in result.stdout


# 2b) Menü seçimi, 1..9 (G7)
@pytest.mark.parametrize("choice", [0, 10])
def test_sda_menu_sinir_disi(choice):
    """SDA: 1-1 (0) ve 9+1 (10) 'Invalid choice' verir, program çökmez."""
    result = run_app(f"{choice}\n9\n")
    assert result.returncode == 0
    assert "Invalid choice" in result.stdout


def test_sda_menu_alt_sinir_1():
    """SDA: alt sınır 1 -> Add Student çalışır."""
    assert "Added Ali with a 90" in run_app("1\nAli\n90\n9\n").stdout


def test_sda_menu_alt_sinir_arti1_2():
    """SDA: 1+1 = 2 -> Update Student çalışır."""
    assert "Ali is not found!" in run_app("2\nAli\n9\n").stdout


def test_sda_menu_ust_sinir_eksi1_8():
    """SDA: 9-1 = 8 -> Calculate Average çalışır."""
    assert "No students found yet!" in run_app("8\n9\n").stdout


def test_sda_menu_ust_sinir_9():
    """SDA: üst sınır 9 -> program kapanır."""
    result = run_app("9\n")
    assert result.returncode == 0
    assert "Closing the program" in result.stdout


# 2c) Öğrenci sayısı, ortalama/topper için en az 1 (G9)
def test_sda_ogrenci_sayisi_0():
    """SDA: n = 0 (alt sınırın bir altı) -> uyarı, ZeroDivisionError yok."""
    result = run_app("8\n7\n9\n")
    assert result.returncode == 0
    assert result.stdout.count("No students found yet!") == 2


def test_sda_ogrenci_sayisi_1():
    """SDA: n = 1 (alt sınır) -> ortalama ve topper tek öğrencinin kendisi."""
    result = run_app("1\nAli\n77\n8\n7\n9\n")
    assert "Average grade is: 77.0" in result.stdout
    assert "Topper name is: ('Ali', 77)" in result.stdout


def test_sda_ogrenci_sayisi_2():
    """SDA: n = 2 (alt sınırın bir üstü) -> ortalama iki notun ortalaması."""
    result = run_app("1\nAli\n80\n1\nVeli\n70\n8\n9\n")
    assert "Average grade is: 75.0" in result.stdout


# ===========================================================================
# 3) KARAR TABLOSU TESTİ (G8)
#    Koşul 1: İşlem          Ekle | Ekle | Güncelle | Güncelle | Sil | Sil
#    Koşul 2: İsim listede?   H   |  E   |    H     |    E     |  H  |  E
#    Eylem  : Not sorulur?    E   |  H   |    H     |    E     |  H  |  H
#    Eylem  : Sonuç         Eklenir|Uyarı|Bulunamadı|Güncellenir|Bulunamadı|Silinir
# ===========================================================================

ON = "1\nAli\n90\n"   # ön koşul: Ali listede (koşul 2 = E)

KARAR_TABLOSU = [
    # kural, girdi, not sorulma sayısı (ön koşul dahil), beklenen mesaj
    ("K1 Ekle-H",     "1\nAli\n90\n4\n9\n",        1, "Added Ali with a 90"),
    ("K2 Ekle-E",     ON + "1\nAli\n4\n9\n",       1, "Ali already exists!"),
    ("K3 Guncelle-H", "2\nAli\n4\n9\n",            0, "Ali is not found!"),
    ("K4 Guncelle-E", ON + "2\nAli\n95\n4\n9\n",   2, "Ali : 95"),
    ("K5 Sil-H",      "3\nAli\n9\n",               0, "Ali is not found!"),
    ("K6 Sil-E",      ON + "3\nAli\n4\n9\n",       1, "Ali has been successfully deleted"),
]


@pytest.mark.parametrize("kural,girdi,not_sayisi,beklenen", KARAR_TABLOSU,
                         ids=[k[0] for k in KARAR_TABLOSU])
def test_karar_tablosu(kural, girdi, not_sayisi, beklenen):
    """Karar tablosunun her kuralı (sütunu) için bir test."""
    result = run_app(girdi)
    assert result.returncode == 0, kural
    assert result.stdout.count("Enter the grade of the student:") == not_sayisi
    assert beklenen in result.stdout


# ===========================================================================
# 4) DURUM GEÇİŞ TESTİ
#    Durumlar: S0 = Liste boş, S1 = Liste dolu, SON = Program kapandı
#    S0 --ekle(yeni)--> S1         S1 --ekle(yeni / mevcut)--> S1
#    S0 --sil/güncelle--> S0       S1 --sil(son öğrenci)--> S0
#    S0 --ortalama/topper--> S0    S1 --sil(n>1)--> S1
#    S0, S1 --9--> SON
# ===========================================================================

def test_dg_s0_ekle_s1():
    """S0 -> S1: boş listeye ekleme yapılınca liste dolar."""
    result = run_app("4\n1\nAli\n90\n4\n9\n")
    assert "No students found yet!" in result.stdout     # önce S0
    assert "Ali : 90" in result.stdout                   # sonra S1


def test_dg_s1_son_ogrenci_silinir_s0():
    """S1 -> S0: son öğrenci silinince liste boşa döner, ortalama uyarı verir."""
    result = run_app("1\nAli\n90\n3\nAli\n8\n9\n")
    assert "No students found yet!" in result.stdout


def test_dg_s1_sil_n_buyuk_1_s1_kalir():
    """S1 -> S1: iki öğrenciden biri silinince liste dolu kalır."""
    result = run_app("1\nAli\n90\n1\nVeli\n80\n3\nAli\n4\n9\n")
    assert "Veli : 80" in result.stdout
    assert "No students found yet!" not in result.stdout


def test_dg_s0_gecersiz_islemler_s0_kalir():
    """S0 -> S0: boşken sil / güncelle / ortalama / topper durumu değiştirmez."""
    result = run_app("3\nAli\n2\nAli\n8\n7\n4\n9\n")
    assert result.returncode == 0
    assert result.stdout.count("No students found yet!") == 3   # 8, 7, 4


def test_dg_s1_cikis_son():
    """S1 -> SON: dolu listedeyken 9 ile program kapanır."""
    result = run_app("1\nAli\n90\n9\n")
    assert result.returncode == 0
    assert result.stdout.rstrip().endswith("Closing the program")


# ===========================================================================
# 5) KULLANIM DURUMU TESTİ — UC-1 Öğrenci Ekle (aktör: öğretim elemanı)
#    Ana senaryo : menü 1 -> ad -> not -> öğrenci eklenir
#    Alternatif A: ad zaten kayıtlı -> uyarı, not sorulmaz
#    Alternatif B: not sayı değil  -> uyarı, not tekrar sorulur
#    Alternatif C: not aralık dışı -> reddedilmeli (B3)
# ===========================================================================

def test_uc1_ana_senaryo():
    """UC-1 ana senaryo: öğrenci eklenir ve listede görünür."""
    result = run_app("1\nAyse\n85\n4\n9\n")
    assert "Added Ayse with a 85" in result.stdout
    assert "Ayse : 85" in result.stdout


def test_uc1_alternatif_a_kayitli_ad():
    """UC-1 alternatif A: kayıtlı ad için uyarı verilir, eski not korunur."""
    result = run_app("1\nAyse\n85\n1\nAyse\n4\n9\n")
    assert "Ayse already exists!" in result.stdout
    assert "Ayse : 85" in result.stdout


def test_uc1_alternatif_b_sayi_olmayan_not():
    """UC-1 alternatif B: harf girilince not tekrar sorulur."""
    result = run_app("1\nAyse\nseksen\n85\n4\n9\n")
    assert "Please enter a valid number!" in result.stdout
    assert "Ayse : 85" in result.stdout


@pytest.mark.xfail(strict=True, reason="B3: notta 0..100 aralık kontrolü yok")
def test_uc1_alternatif_c_aralik_disi_not():
    """UC-1 alternatif C: 150 girilince reddedilmeli; program kabul ediyor."""
    result = run_app("1\nAyse\n150\n4\n9\n")
    assert "Ayse : 150" not in result.stdout
