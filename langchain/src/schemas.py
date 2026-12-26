from pydantic import BaseModel, Field


class CandidateInfo(BaseModel):
    """Thông tin liên hệ cơ bản, trích xuất ở local (không gửi sang LLM)."""
    full_name: str = "Chưa xác định"
    email: str | None = None
    phone: str | None = None

class EvidenceItem(BaseModel):
    """Mỗi nhận định của AI bắt buộc phải kèm 1 đoạn trích nguyên văn từ CV."""
    claim: str = Field(description="Nhận định về ứng viên (VD: Có 3 năm kinh nghiệm Python)")
    evidence_quote: str = Field(description="Đoạn trích nguyên văn từ CV đã lọc PII")


class CVAssessment(BaseModel):
    """Cấu trúc đầu ra bắt buộc mà OpenAI phải trả về."""
    years_experience: float = Field(ge=0, description="Tổng số năm kinh nghiệm liên quan")
    matched_skills: list[str] = Field(description="Các kỹ năng khớp với JD")
    gaps: list[str] = Field(description="Các yêu cầu trong JD mà CV chưa thể hiện")
    evidence: list[EvidenceItem] = Field(description="Danh sách bằng chứng trích từ CV")
    needs_human_review: bool = Field(
        description="True nếu thông tin mơ hồ hoặc cần HR kiểm tra lại"
    )


class VerificationReport(BaseModel):
    """Kết quả kiểm chứng bằng code ở tầng Guardrails."""
    is_grounded: bool
    missing_quotes: list[str]
    unsupported_skills: list[str]
    unsupported_claims: list[str]
    years_supported: bool
