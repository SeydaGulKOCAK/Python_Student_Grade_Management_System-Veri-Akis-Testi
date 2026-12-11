"""
BEYAZ KUTU + BİRİM TESTLERİ — hedef: Student_Grade_Management_System_fixed.py

Bu dosyadaki birim testleri fonksiyonları modülden doğrudan çağırır (subprocess yok).
Klavye girişi (input) bir koçan (stub) ile değiştirilir: test, input'un ne
döndüreceğini kendisi belirler. Böylece her fonksiyon diğerlerinden izole edilir.

Kapsama ölçümü:
    python -m coverage run --branch --source=Student_Grade_Management_System_fixed \
        -m pytest -q test_beyaz_kutu.py
    python -m coverage report -m

Çevrimsel karmaşıklık:
    python -m radon cc -s Student_Grade_Management_System_fixed.py
"""

import subprocess
import sys

import pytest

import Student_Grade_Management_System_fixed as app

SCRIPT = "Student_Grade_Management_System_fixed.py"


@pytest.fixture(autouse=True)
def bos_liste():
    """Her testten önce ve sonra global sözlük temizlenir (testler birbirini etkilemez)."""
    app.student_grades.clear()
    yield
    app.student_grades.clear()


def input_kocani(monkeypatch, *cevaplar):
    """input() yerine geçen koçan: sırayla verilen cevapları döndürür."""
    sira = iter(cevaplar)
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(sira))


# ===========================================================================
# 1) BİRİM TESTLERİ — her fonksiyonun her iki dalı (karar kapsama)
# ===========================================================================

def test_birim_add_student_yeni(capsys):
    app.add_student("Ali", 90)
    assert app.student_grades == {"Ali": 90}
    assert "Added Ali with a 90" in capsys.readouterr().out


def test_birim_add_student_mevcut_not_ezilmez(capsys):
    app.student_grades["Ali"] = 90
    app.add_student("Ali", 70)
    assert app.student_grades["Ali"] == 90
    assert "already exists" in capsys.readouterr().out


def test_birim_update_student_var():
    app.student_grades["Ali"] = 90
    app.update_student("Ali", 95)
    assert app.student_grades["Ali"] == 95


def test_birim_update_student_yok(capsys):
    app.update_student("Veli", 95)
    assert app.student_grades == {}
    assert "Veli is not found!" in capsys.readouterr().out


def test_birim_del_student_var():
    app.student_grades["Ali"] = 90
    app.del_student("Ali")
    assert app.student_grades == {}


def test_birim_del_student_yok(capsys):
    app.del_student("Ali")
    assert "Ali is not found!" in capsys.readouterr().out


def test_birim_display_bos(capsys):
    app.display_all_students()
    assert "No students found yet!" in capsys.readouterr().out


def test_birim_display_dolu(capsys):
    app.student_grades.update({"Ali": 90, "Veli": 80})
    app.display_all_students()
    out = capsys.readouterr().out
    assert "Ali : 90" in out and "Veli : 80" in out


def test_birim_search_bulunur(monkeypatch, capsys):
    app.student_grades["Ali"] = 90
    input_kocani(monkeypatch, "Ali")
    app.search_students()
    assert "Student Ali is found" in capsys.readouterr().out


def test_birim_search_bulunamaz(monkeypatch, capsys):
    input_kocani(monkeypatch, "Ali")
    app.search_students()
    assert "Student Ali is not found!" in capsys.readouterr().out


def test_birim_find_topper_bos(capsys):
    app.find_topper()
    assert "No students found yet!" in capsys.readouterr().out


def test_birim_find_topper_dolu(capsys):
    app.student_grades.update({"Ali": 90, "Veli": 95})
    app.find_topper()
    assert "('Veli', 95)" in capsys.readouterr().out


def test_birim_average_bos(capsys):
    app.average_marks()
    assert "No students found yet!" in capsys.readouterr().out


def test_birim_average_dolu(capsys):
    app.student_grades.update({"Ali": 90, "Veli": 85})
    app.average_marks()
    assert "Average grade is: 87.5" in capsys.readouterr().out


def test_birim_read_int_gecerli(monkeypatch):
    input_kocani(monkeypatch, "42")
    assert app.read_int("?") == 42


def test_birim_read_int_gecersiz_sonra_gecerli(monkeypatch, capsys):
    input_kocani(monkeypatch, "abc", "42")
    assert app.read_int("?") == 42
    assert "Please enter a valid number!" in capsys.readouterr().out


def test_birim_ask_and_add_yeni(monkeypatch):
    input_kocani(monkeypatch, "Ali", "90")
    app.ask_and_add()
    assert app.student_grades == {"Ali": 90}


def test_birim_ask_and_add_mevcut_not_sorulmaz(monkeypatch):
    app.student_grades["Ali"] = 90
    input_kocani(monkeypatch, "Ali")          # tek cevap: not sorulsaydı StopIteration olurdu
    app.ask_and_add()
    assert app.student_grades["Ali"] == 90


def test_birim_ask_and_update_yok_not_sorulmaz(monkeypatch):
    input_kocani(monkeypatch, "Veli")         # tek cevap
    app.ask_and_update()
    assert app.student_grades == {}


def test_birim_ask_and_update_var(monkeypatch):
    app.student_grades["Ali"] = 90
    input_kocani(monkeypatch, "Ali", "95")
    app.ask_and_update()
    assert app.student_grades["Ali"] == 95


# ===========================================================================
# 2) TEMEL YOLLAR TESTİ — sort_students (satır 61-75)
#    Karar düğümleri: if name (64), elif grade (69), for (67), for (72)
#    V(G) = karar sayısı + 1 = 4 + 1 = 5  (radon: A (5))
#    Yol 1: name  -> liste boş  (for 0 tur)
#    Yol 2: name  -> liste dolu (for >= 1 tur)
#    Yol 3: grade -> liste boş
#    Yol 4: grade -> liste dolu
#    Yol 5: ne name ne grade -> "Invalid choice"
# ===========================================================================

def test_yol1_name_bos(monkeypatch, capsys):
    input_kocani(monkeypatch, "name")
    app.sort_students()
    assert capsys.readouterr().out.strip() == "Students sorted by name:"


def test_yol2_name_dolu(monkeypatch, capsys):
    app.student_grades.update({"Veli": 80, "Ali": 90})
    input_kocani(monkeypatch, "name")
    app.sort_students()
    out = capsys.readouterr().out
    assert out.index("Ali 90") < out.index("Veli 80")


def test_yol3_grade_bos(monkeypatch, capsys):
    input_kocani(monkeypatch, "grade")
    app.sort_students()
    assert capsys.readouterr().out.strip() == "Students sorted by grades:"


def test_yol4_grade_dolu(monkeypatch, capsys):
    app.student_grades.update({"Ali": 90, "Veli": 80})
    input_kocani(monkeypatch, "grade")
    app.sort_students()
    out = capsys.readouterr().out
    assert out.index("Veli 80") < out.index("Ali 90")


def test_yol5_gecersiz(monkeypatch, capsys):
    input_kocani(monkeypatch, "yas")
    app.sort_students()
    assert "Invalid choice" in capsys.readouterr().out


# ===========================================================================
# 3) KARAR KAPSAMA — main (satır 115-152), V(G) = 11
#    Menünün 9 dalı + else dalı tek akışta en az bir kez çalıştırılır.
# ===========================================================================

def test_main_tum_dallar(monkeypatch, capsys):
    input_kocani(monkeypatch,
                 "1", "Ali", "90",          # 1 Ekle
                 "2", "Ali", "95",          # 2 Güncelle
                 "4",                       # 4 Listele
                 "5", "Ali",                # 5 Ara
                 "6", "name",               # 6 Sırala
                 "7",                       # 7 Topper
                 "8",                       # 8 Ortalama
                 "3", "Ali",                # 3 Sil
                 "0",                       # else dalı
                 "9")                       # 9 Çıkış
    app.main()
    out = capsys.readouterr().out
    for beklenen in ["Added Ali with a 90", "updated 95", "Ali : 95",
                     "Student Ali is found", "Students sorted by name:",
                     "('Ali', 95)", "Average grade is: 95.0",
                     "successfully deleted", "Invalid choice", "Closing the program"]:
        assert beklenen in out


# ===========================================================================
# 4) DUMAN TESTİ — programın tamamı (gerçek süreç) temel işlevlerde çöküyor mu?
# ===========================================================================

def test_duman_tum_menu_bir_kez():
    result = subprocess.run(
        [sys.executable, SCRIPT],
        input="1\nAli\n90\n2\nAli\n95\n3\nAli\n4\n5\nAli\n6\nname\n7\n8\n9\n",
        text=True, capture_output=True, timeout=5)
    assert result.returncode == 0
    assert "Traceback" not in result.stderr
    assert "Closing the program" in result.stdout


# ===========================================================================
# 5) HATA TAHMİNLEME — tecrübeye dayalı, "nerede hata olabilir?" sorusuyla
# ===========================================================================

@pytest.mark.xfail(strict=True, reason="B5: isimdeki baş/son boşluk kırpılmıyor")
def test_ht_bas_bosluklu_isim_ayni_ogrenci_olmali(monkeypatch):
    """' Ali' ile 'Ali' aynı öğrenci sayılmalı; program iki ayrı kayıt açıyor."""
    input_kocani(monkeypatch, " Ali", "90", "Ali", "80")
    app.ask_and_add()
    app.ask_and_add()
    assert len(app.student_grades) == 1


def test_ht_esit_notta_yalniz_ilk_ogrenci_topper(capsys):
    """Gözlem: eşit notlu iki öğrenciden yalnızca ilk eklenen gösterilir."""
    app.student_grades.update({"Ali": 90, "Veli": 90})
    app.find_topper()
    out = capsys.readouterr().out
    assert "('Ali', 90)" in out and "Veli" not in out


def test_ht_alt_cizgili_sayi_kabul_edilir(monkeypatch):
    """Gözlem: Python int() '9_0' girdisini 90 olarak kabul ediyor."""
    input_kocani(monkeypatch, "9_0")
    assert app.read_int("?") == 90
