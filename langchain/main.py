# main.py
import json
from src.orchestrator import run_harness


if __name__ == "__main__":
    sample_jd = """
    Vị trí: Backend Python Developer
    Yêu cầu: Tối thiểu 2 năm kinh nghiệm Python, thành thạo FastAPI và PostgreSQL.
    """

    sample_cv = """
    Nguyễn Văn A - Email: nguyenvana@gmail.com - SĐT: 0912345678
    Kinh nghiệm: 3 năm làm Backend Developer.
    Kỹ năng chính: Python, FastAPI, PostgreSQL, Docker.
    """

    output = run_harness(sample_jd, sample_cv)
    print(json.dumps(output, indent=2, ensure_ascii=False))