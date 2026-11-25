import subprocess
import sys

SCRIPT = "Student_Grade_Management_System.py"


def run_app(inputs: str):
    return subprocess.run(
        [sys.executable, SCRIPT],
        input=inputs,
        text=True,
        capture_output=True,
        timeout=5
    )


def test_ur_anomaly_delete_before_grade_defined():
    """
    A1 - UR (Undefined-Referenced) Anomalisi Testi:
    Kullanıcı önce 1 veya 2 seçmeden direkt 3 (Delete) seçerse
    'grade' değişkeni tanımlanmadan del_student(name, grade) içine gönderilir
    ve UnboundLocalError oluşur. (Satır 111 -> 112, arada 102/107 yok)
    """
    result = run_app("3\nAli\n9\n")
    assert "UnboundLocalError" in result.stderr
    assert "grade" in result.stderr


def test_ur_anomaly_stale_grade_after_add():
    """
    A1 - UR Anomalisinin Çökmeyen Yolu:
    Önce 1 (Add) seçilirse 102. satırdaki 'grade' tanımı 112. satıra ulaşır.
    Silme işlemi bu eski değerle (90) çağrılır, program çökmez ama
    anlamsız bir def-use çifti (102 -> 112) oluşur.
    Yukarıdaki testten tek farkı yolun 102. satırdan geçmesidir.
    """
    result = run_app("1\nAli\n90\n3\nVeli\n9\n")
    assert result.returncode == 0
    assert "UnboundLocalError" not in result.stderr
    assert "Veli is not found!" in result.stdout


def test_dd_anomaly_add_overwrites_grade():
    """
    A5 - DD (Defined-Defined) Anomalisi Testi:
    Aynı isimle iki kez 1 (Add) seçilirse 17. satırdaki
    student_grades[name] tanımı, arada hiç kullanılmadan yeniden tanımlanır.
    İlk not (90) uyarı verilmeden kaybolur.
    """
    result = run_app("1\nAli\n90\n1\nAli\n70\n4\n9\n")
    assert result.returncode == 0
    assert "Ali : 70" in result.stdout
    assert "Ali : 90" not in result.stdout


def test_empty_dict_average_flow():
    """
    A3 - Boş Veri Akışı Testi:
    Hiç öğrenci eklenmeden 8 (Average) seçilirse student_grades boş olduğu için
    ZeroDivisionError oluşur. (Def-clear yol: satır 13 -> 81)
    """
    result = run_app("8\n9\n")
    assert "ZeroDivisionError" in result.stderr


def test_empty_dict_topper_flow():
    """
    A4 - Boş Veri Akışı Testi:
    Hiç öğrenci eklenmeden 7 (Find Topper) seçilirse ValueError oluşur.
    (Def-clear yol: satır 13 -> 77)
    """
    result = run_app("7\n9\n")
    assert "ValueError" in result.stderr


def test_normal_add_and_view_flow():
    """
    Normal Veri Akışı Testi:
    1 (Add) -> 4 (View) -> 9 (Exit) akışında verinin doğru taşındığını doğrular.
    """
    result = run_app("1\nAyse\n90\n4\n9\n")
    assert result.returncode == 0
    assert "Added Ayse with a 90" in result.stdout
    assert "Ayse : 90" in result.stdout
