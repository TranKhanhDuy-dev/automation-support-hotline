import re

SPAM_WORDS = [
    "kiếm tiền",
    "kiếm tiền online",
    "làm giàu",
    "đầu tư",
    "đầu tư bitcoin",
    "tiền ảo",
    "coin",
    "tiền điện tử",
    "casino",
    "cá cược",
    "đánh bạc",
    "lô đề",
    "vay nóng",
    "cho vay",
    "lãi suất thấp",
    "trúng thưởng",
    "quà tặng",
    "miễn phí",
    "click vào đây",
    "bấm vào đây",
    "link bên dưới",
    "khuyến mãi",
    "giảm giá sốc",
    "mua ngay",
    "ưu đãi đặc biệt",
    "hot girl",
    "18+",
    "sex",
    "hack",
    "crack",
    "key bản quyền",
]

MIN_LENGTH = 15
MAX_LENGTH = 3000


def validate_request(subject: str, detail: str):

    text = f"{subject}\n{detail}".strip().lower()

    # quá ngắn
    if len(text) < MIN_LENGTH:
        return False, "TOO_SHORT", "Vui lòng mô tả yêu cầu chi tiết hơn."

    # quá dài
    if len(text) > MAX_LENGTH:
        return False, "TOO_LONG", "Yêu cầu quá dài."

    # lặp ký tự
    if re.search(r"(.)\1{8,}", text):
        return False, "SPAM", "Phát hiện nội dung có dấu hiệu spam."

    # chỉ toàn số hoặc ký tự đặc biệt
    if re.fullmatch(r"[\W\d_]+", text):
        return False, "INVALID_CONTENT", "Nội dung không hợp lệ."

    # từ khóa spam
    for word in SPAM_WORDS:
        if word in text:
            return False, "SPAM", "Nội dung chứa tin nhắn rác."

    return True, None, None