import { useState } from "react";
import "./SupportForm.css";
import CreatableSelect from "react-select/creatable";
import { apiFetch } from "../api/api";

export default function SupportForm() {
    const [formData, setFormData] = useState({
        fullName: "",
        email: "",
        subject: "",
        requestDetail: "",
    });

    const subjectOptions = [
        { value: "Đăng nhập tài khoản", label: "Đăng nhập tài khoản" },
        { value: "Quên mật khẩu", label: "Quên mật khẩu" },
        { value: "Thanh toán thất bại", label: "Thanh toán thất bại" },
        { value: "Yêu cầu hoàn tiền", label: "Yêu cầu hoàn tiền" },
        { value: "Thắc mắc hóa đơn", label: "Thắc mắc hóa đơn" },
        { value: "Lỗi kỹ thuật", label: "Lỗi kỹ thuật" },
        { value: "Lỗi website", label: "Lỗi website" },
        { value: "Ứng dụng bị lỗi", label: "Ứng dụng bị lỗi" },
        { value: "Đề xuất tính năng", label: "Đề xuất tính năng" },
        { value: "Khiếu nại dịch vụ", label: "Khiếu nại dịch vụ" },
        { value: "Kiểm tra đơn hàng", label: "Kiểm tra đơn hàng" },
        { value: "Giao hàng chậm", label: "Giao hàng chậm" },
        { value: "Spam", label: "Spam" },
        { value: "Yêu cầu trùng lặp", label: "Yêu cầu trùng lặp" },
        { value: "Hỗ trợ khẩn cấp", label: "Hỗ trợ khẩn cấp" },
        { value: "Thiếu thông tin", label: "Thiếu thông tin" }
    ];
    const [subject, setSubject] = useState(null);
    const [messages, setMessages] = useState([
        {
            sender: "ai",
            text: "Xin chào! Tôi là trợ lý AI. Hãy mô tả vấn đề của bạn để tôi hỗ trợ."
        }
    ]);

    const handleChange = (e) => {
        setFormData({
        ...formData,
        [e.target.name]: e.target.value,
        });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();

        setMessages((prev) => [
            ...prev,
            {
                sender: "user",
                text: formData.requestDetail
            }
        ]);

        try {
            const response = await apiFetch("/support", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify(formData),
            });

            const data = await response.json();

            const ticket = data.ticket;

            let message;

            if (ticket.status === "Chuyển nhân viên") {
                message =
                    "Xin lỗi, tôi chưa có đủ thông tin để trả lời yêu cầu này.\n" +
                    "Yêu cầu của bạn đã được chuyển đến nhân viên hỗ trợ.\n" +
                    `Mã yêu cầu: ${ticket.ticketId}`;
            }

            else{
                message = ticket.answer
            }

            setMessages((prev) => [
                ...prev,
                {
                    sender: "ai",
                    text: message,
                    ticket
                }
            ]);

        } catch (err) {

            console.error(err);

            let message = "Đã xảy ra lỗi, vui lòng thử lại.";

            if (err.response?.data?.detail) {

                message = err.response.data.detail.message;

            } else if (err.message) {

                message = err.message;

            }

            setMessages((prev) => [
                ...prev,
                {
                    sender: "ai",
                    text: `${message}`
                }
            ]);
        }
    };

  return (
    <div className="support-container">
        {/* LEFT */}
        <div className="left-panel">
        <h2>Hỗ trợ khách hàng</h2>

        <p className="description">
            Hệ thống AI sẽ tự động phân tích yêu cầu, trả lời nếu có thể hoặc chuyển đến nhân viên hỗ trợ.
        </p>

        <form onSubmit={handleSubmit}>
            <div className="form-group">
            <label>Họ và tên</label>

            <input
                type="text"
                name="fullName"
                value={formData.fullName}
                onChange={handleChange}
                placeholder="Nhập họ và tên"
                required
            />
            </div>

            <div className="form-group">
            <label>Email</label>

            <input
                type="email"
                name="email"
                value={formData.email}
                onChange={handleChange}
                placeholder="emailCuaBan@email.com"
                required
            />
            </div>

            <div className="form-group">
                <label>Chủ đề</label>

                <CreatableSelect
                    options={subjectOptions}
                    value={subject}
                    onChange={(selected) => {
                    setSubject(selected);

                    setFormData({
                        ...formData,
                        subject: selected?.value || "",
                    });
                    }}
                    placeholder="Chọn hoặc nhập nội dung chính..."
                    isClearable
                    isSearchable
                    formatCreateLabel={(inputValue) =>
                    `Sử dụng "${inputValue}"`
                    }
                />
            </div>

            <div className="form-group">
            <label>Chi tiết yêu cầu</label>

            <textarea
                name="requestDetail"
                value={formData.requestDetail}
                onChange={handleChange}
                rows="4"
                placeholder="Mô tả chi tiết vấn đề của bạn..."
                required
            />
            </div>

            <button type="submit">Gửi yêu cầu</button>
        </form>
        </div>

        {/* RIGHT */}
        <div className="right-panel">
            <div className="chat-header">
                🤖 Trợ lý AI
            </div>

            <div className="chat-body">
                {messages.map((msg, index) => (
                    <div
                        key={index}
                        className={`message ${
                            msg.sender === "user"
                                ? "user-message"
                                : "ai-message"
                        }`}
                    >
                        <div className="avatar">
                            {msg.sender === "ai" ? "🤖" : "👤"}
                        </div>

                        <div
                            className={`bubble ${
                                msg.sender === "user"
                                    ? "user-bubble"
                                    : "ai-bubble"
                            }`}
                        >
                            <div className="bubble-title">
                                {msg.sender === "ai"
                                    ? "Trợ lý AI"
                                    : "Bạn"}
                            </div>

                            <p>{msg.text}</p>
                            {
                                msg.ticket?.sources?.length > 0 && (

                                    <div className="message-sources">

                                        <div className="source-title">
                                            Nguồn tham khảo
                                        </div>

                                        {
                                            msg.ticket.sources.map((source, index) => (

                                                <a
                                                    key={index}
                                                    href={source.url}
                                                    target="_blank"
                                                    rel="noopener noreferrer"
                                                    className="source-link"
                                                >
                                                    📄 {source.title} (Trang {source.page})
                                                </a>

                                            ))
                                        }

                                    </div>

                                )
                            }
                        </div>
                    </div>
                ))}
            </div>
        </div>
    </div>
    );
}