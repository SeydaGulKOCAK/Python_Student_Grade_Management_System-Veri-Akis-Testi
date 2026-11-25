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


def run_pylint_unused_argument():
    return subprocess.run(
        [sys.executable, "-m", "pylint", SCRIPT,
         "--disable=all", "--enable=unused-argument"],
        text=True, capture_output=True, timeout=60
    )


def test_ur_anomaly_delete_before_grade_defined():
    """A1 (UR): Direkt 3 seçilirse grade, 102/107'ye uğramadan 112'de kullanılır."""
    result = run_app("3\nAli\n9\n")
    assert "UnboundLocalError" in result.stderr
    assert "grade" in result.stderr


def test_ur_anomaly_stale_grade_after_add():
    """A1 (çökmeyen yol): 102'deki eski grade değeri 112'ye taşınır, program çökmez."""
    result = run_app("1\nAli\n90\n3\nVeli\n9\n")
    assert result.returncode == 0
    assert "UnboundLocalError" not in result.stderr
    assert "Veli is not found!" in result.stdout


def test_du_anomaly_unused_grade_parameter():
    """A2 (DU): del_student'taki grade parametresi (29) hiç kullanılmaz; pylint W0613."""
    result = run_pylint_unused_argument()
    assert f"{SCRIPT}:29:" in result.stdout
    assert "Unused argument 'grade'" in result.stdout


def test_du_anomaly_update_missing_student():
    """A6 (DU): Olmayan öğrenci güncellenirken grade (107) okunur ama kullanılmaz."""
    result = run_app("2\nVeli\n80\n9\n")
    assert result.returncode == 0
    assert "Enter the grade of the student:" in result.stdout
    assert "Veli is not found!" in result.stdout


def test_dd_anomaly_add_overwrites_grade():
    """A5 (DD): Aynı isimle tekrar eklemede 17'deki eski not kullanılmadan ezilir."""
    result = run_app("1\nAli\n90\n1\nAli\n70\n4\n9\n")
    assert result.returncode == 0
    assert "Ali : 70" in result.stdout
    assert "Ali : 90" not in result.stdout


def test_empty_dict_average_flow():
    """A3: Sözlük boşken 13 -> 81 yolu ZeroDivisionError verir."""
    result = run_app("8\n9\n")
    assert "ZeroDivisionError" in result.stderr


def test_empty_dict_topper_flow():
    """A4: Sözlük boşken 13 -> 77 yolu ValueError verir."""
    result = run_app("7\n9\n")
    assert "ValueError" in result.stderr


def test_normal_add_and_view_flow():
    """Normal akış: 1 (Add) -> 4 (View) -> 9 (Exit) veriyi doğru taşır."""
    result = run_app("1\nAyse\n90\n4\n9\n")
    assert result.returncode == 0
    assert "Added Ayse with a 90" in result.stdout
    assert "Ayse : 90" in result.stdout
