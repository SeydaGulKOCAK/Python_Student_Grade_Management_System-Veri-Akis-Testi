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


# --- Bulguların düzeltildiğini doğrulayan testler ---

def test_delete_without_prior_grade_no_crash():
    """A1 & A2 Düzeltme Doğrulaması: Direkt 3 (Sil) seçildiğinde artık çökmez."""
    result = run_app("3\nAli\n9\n")
    assert result.returncode == 0
    assert "UnboundLocalError" not in result.stderr
    assert "Ali is not found!" in result.stdout


def test_empty_dict_average_no_crash():
    """A3 Düzeltme Doğrulaması: Boş sözlükte ortalama alınca ZeroDivisionError vermez."""
    result = run_app("8\n9\n")
    assert result.returncode == 0
    assert "ZeroDivisionError" not in result.stderr
    assert "No students found yet!" in result.stdout


def test_empty_dict_topper_no_crash():
    """A4 Düzeltme Doğrulaması: Boş sözlükte topper arayınca ValueError vermez."""
    result = run_app("7\n9\n")
    assert result.returncode == 0
    assert "ValueError" not in result.stderr
    assert "No students found yet!" in result.stdout


def test_add_existing_student_keeps_grade():
    """A5 Düzeltme Doğrulaması: Aynı isimle tekrar ekleme eski notu silmez, uyarı verir."""
    result = run_app("1\nAli\n90\n1\nAli\n70\n4\n9\n")
    assert result.returncode == 0
    assert "Ali already exists!" in result.stdout
    assert "Ali : 90" in result.stdout
    assert "Ali : 70" not in result.stdout


def test_average_is_not_truncated():
    """B1 Düzeltme Doğrulaması: 90 ve 85'in ortalaması 87 değil 87.5 çıkar."""
    result = run_app("1\nAli\n90\n1\nVeli\n85\n8\n9\n")
    assert result.returncode == 0
    assert "Average grade is: 87.5" in result.stdout


def test_invalid_input_no_crash():
    """B2 Düzeltme Doğrulaması: Menüde ve not girişinde harf girilince program çökmez."""
    result = run_app("abc\n1\nAli\nxyz\n90\n4\n9\n")
    assert result.returncode == 0
    assert "ValueError" not in result.stderr
    assert result.stdout.count("Please enter a valid number!") == 2
    assert "Ali : 90" in result.stdout


# --- Regresyon testleri: normal akışların bozulmadığını doğrular ---

def test_normal_add_and_view_flow():
    """Normal akışın bozulmadığını doğrular (add_student -> display_all_students)."""
    result = run_app("1\nAyse\n90\n4\n9\n")
    assert result.returncode == 0
    assert "Added Ayse with a 90" in result.stdout
    assert "Ayse : 90" in result.stdout


def test_delete_existing_student():
    """Var olan öğrenci silinir ve listeden çıkar (add_student -> del_student)."""
    result = run_app("1\nAli\n90\n3\nAli\n4\n9\n")
    assert result.returncode == 0
    assert "Ali has been successfully deleted" in result.stdout
    assert "No students found yet!" in result.stdout


def test_update_existing_student():
    """Güncellenen not listede görünür (add_student -> update_student -> display)."""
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
