import os
import json

from openai import OpenAI

from services.prompt_service import load_prompt

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

PRIORITY_RULE = {
    "Thông tin": "Thấp",
    "Kỹ thuật": "Cao",
    "Thanh toán": "Trung bình",
    "Khiếu nại": "Trung bình",
    "Khẩn cấp": "Khẩn cấp",
    "Spam": "Thấp",
    "Trùng lặp": "Thấp",
    "Thiếu thông tin": "Thấp"
}

def classify(subject: str, detail: str):

    system_prompt = load_prompt("classify_prompt.txt")

    user_prompt = f"""
        Analyze the following customer support request.

        Return ONLY JSON.

        Subject:
        {subject}

        Request:
        {detail}
    """

    response = client.responses.create(
        model="gpt-4.1-mini",
        instructions=system_prompt,
        input=user_prompt,
        text={
            "format": {
                "type": "json_object"
            }
        }
    )

    result = json.loads(response.output_text)

    result["priority"] = PRIORITY_RULE.get(
        result["category"],
        "Thấp"
    )

    return result