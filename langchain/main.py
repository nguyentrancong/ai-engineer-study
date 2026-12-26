# main.py
import json
from src.orchestrator import run_harness_from_file


if __name__ == "__main__":
    sample_jd = """
    Vị trí: Backend Python Developer
    Yêu cầu: Tối thiểu 2 năm kinh nghiệm Python, thành thạo FastAPI và PostgreSQL.
    """

    # Đổi đường dẫn tới file CV thật của bạn (.pdf hoặc .docx)
    cv_file = "data/candidate.docx"

    output = run_harness_from_file(sample_jd, cv_file)
    print(json.dumps(output, indent=2, ensure_ascii=False))