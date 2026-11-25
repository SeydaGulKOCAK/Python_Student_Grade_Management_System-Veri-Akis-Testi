import subprocess
import sys

SCRIPT = "Student_Grade_Management_System_fixed.py"


def run_app(inputs: str):
    return subprocess.run(
        [sys.executable, SCRIPT],
        input=inputs,
        text=True,
        capture_output=True,
        timeout=5
    )


# Düzeltme testleri

def test_delete_without_prior_grade_no_crash():
    """A1 düzeltmesi: Direkt 3 (Sil) seçildiğinde artık çökmez."""
    result = run_app("3\nAli\n9\n")
    assert result.returncode == 0
    assert "UnboundLocalError" not in result.stderr
    assert "Ali is not found!" in result.stdout


def test_no_unused_argument():
    """A2 düzeltmesi: pylint kullanılmayan parametre (W0613) bulmaz."""
    result = subprocess.run(
        [sys.executable, "-m", "pylint", SCRIPT,
         "--disable=all", "--enable=unused-argument"],
        text=True, capture_output=True, timeout=60
    )
    assert "unused-argument" not in result.stdout


def test_empty_dict_average_no_crash():
    """A3 düzeltmesi: Boş sözlükte ortalama ZeroDivisionError vermez."""
    result = run_app("8\n9\n")
    assert result.returncode == 0
    assert "ZeroDivisionError" not in result.stderr
    assert "No students found yet!" in result.stdout


def test_empty_dict_topper_no_crash():
    """A4 düzeltmesi: Boş sözlükte topper ValueError vermez."""
    result = run_app("7\n9\n")
    assert result.returncode == 0
    assert "ValueError" not in result.stderr
    assert "No students found yet!" in result.stdout


def test_add_existing_student_keeps_grade():
    """A5 düzeltmesi: Aynı isimle tekrar ekleme eski notu ezmez, not da sorulmaz."""
    result = run_app("1\nAli\n90\n1\nAli\n4\n9\n")
    assert result.returncode == 0
    assert "Ali already exists!" in result.stdout
    assert result.stdout.count("Enter the grade of the student:") == 1
    assert "Ali : 90" in result.stdout


def test_update_missing_student_does_not_ask_grade():
    """A6 düzeltmesi: Olmayan öğrenci güncellenirken not sorulmaz."""
    result = run_app("2\nVeli\n4\n9\n")
    assert result.returncode == 0
    assert "Veli is not found!" in result.stdout
    assert "Enter the grade of the student:" not in result.stdout
    assert "No students found yet!" in result.stdout


def test_average_is_not_truncated():
    """B1 düzeltmesi: 90 ve 85'in ortalaması 87 değil 87.5 çıkar."""
    result = run_app("1\nAli\n90\n1\nVeli\n85\n8\n9\n")
    assert result.returncode == 0
    assert "Average grade is: 87.5" in result.stdout


def test_invalid_input_no_crash():
    """B2 düzeltmesi: Menüde ve not girişinde harf girilince program çökmez."""
    result = run_app("abc\n1\nAli\nxyz\n90\n4\n9\n")
    assert result.returncode == 0
    assert "ValueError" not in result.stderr
    assert result.stdout.count("Please enter a valid number!") == 2
    assert "Ali : 90" in result.stdout


# Regresyon testleri

def test_normal_add_and_view_flow():
    """Ekleme ve listeleme akışı bozulmadı."""
    result = run_app("1\nAyse\n90\n4\n9\n")
    assert result.returncode == 0
    assert "Added Ayse with a 90" in result.stdout
    assert "Ayse : 90" in result.stdout


def test_delete_existing_student():
    """Var olan öğrenci silinir ve listeden çıkar."""
    result = run_app("1\nAli\n90\n3\nAli\n4\n9\n")
    assert result.returncode == 0
    assert "Ali has been successfully deleted" in result.stdout
    assert "No students found yet!" in result.stdout


def test_update_existing_student():
    """Güncellenen not listede görünür."""
    result = run_app("1\nAli\n90\n2\nAli\n95\n4\n9\n")
    assert result.returncode == 0
    assert "Ali with marks are updated 95" in result.stdout
    assert "Ali : 95" in result.stdout


def test_topper_with_students():
    """Dolu sözlükte en yüksek not doğru bulunur."""
    result = run_app("1\nAli\n90\n1\nVeli\n85\n7\n9\n")
    assert result.returncode == 0
    assert "Topper name is: ('Ali', 90)" in result.stdout


def test_sort_by_grade():
    """Notlara göre sıralama küçükten büyüğe yapılır."""
    result = run_app("1\nAli\n90\n1\nVeli\n85\n6\ngrade\n9\n")
    assert result.returncode == 0
    assert result.stdout.index("Veli 85") < result.stdout.index("Ali 90")


def test_sort_by_name():
    """İsme göre sıralama alfabetik yapılır."""
    result = run_app("1\nVeli\n85\n1\nAli\n90\n6\nname\n9\n")
    assert result.returncode == 0
    assert result.stdout.index("Ali 90") < result.stdout.index("Veli 85")


def test_search_existing_student():
    """Eklenen öğrenci aramada bulunur."""
    result = run_app("1\nAli\n90\n5\nAli\n9\n")
    assert result.returncode == 0
    assert "Student Ali is found" in result.stdout
