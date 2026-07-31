import { useEffect, useState } from "react";
import { apiFetch } from "../api/api";
import "./TicketManagement.css";

export default function TicketManagement() {

    const [tickets, setTickets] = useState([]);
    const [selectedTicket, setSelectedTicket] = useState(null);
    const [reply, setReply] = useState("");
    const [category, setCategory] = useState("");
    const [priority, setPriority] = useState("");
    const [queue, setQueue] = useState("");
    const [status, setStatus] = useState("");
    const [saving,setSaving]=useState(false);

    const statusMap = {
        AI_PROCESSING: "Đang xử lý",
        RESOLVED: "Đã xử lý",
        ESCALATED: "Chuyển nhân viên"
    };

    const priorityMap = {
        LOW: "Thấp",
        MEDIUM: "Trung bình",
        HIGH: "Cao",
        CRITICAL: "Khẩn cấp"
    };

    useEffect(() => {
        loadTickets();
    }, []);

    const loadTickets = async () => {

        try {

            const response = await apiFetch("/tickets");

            const data = await response.json();

            setTickets(data.tickets || []);

        }
        catch (err) {

            console.error(err);

        }

    };

    const loadTicket = async (ticketId) => {

        try {

            const response = await apiFetch(`/ticket/${ticketId}`);

            const data = await response.json();

            setSelectedTicket(data.ticket);

            setReply(data.ticket.answer || "");
            setCategory(data.ticket.category);
            setPriority(data.ticket.priority);
            setQueue(data.ticket.queue);
            setStatus(data.ticket.status);

        }
        catch (err) {

            console.error(err);

        }

    };

    const resolveTicket = async () => {

        if (!reply.trim()) {
            alert("Vui lòng nhập phản hồi.");
            return;
        }

        try {

            const response = await apiFetch(
                `/ticket/${selectedTicket.ticketId}`,
                {
                    method: "PUT",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        answer: reply
                    })
                }
            );

            const data = await response.json();

            if (!response.ok) {
                alert(data.detail);
                return;
            }

            setSelectedTicket(data.ticket);

            setTickets(prev =>
                prev.map(ticket =>
                    ticket.ticketId === data.ticket.ticketId
                        ? data.ticket
                        : ticket
                )
            );

            setReply("");

            alert("Đã cập nhật.");

        }
        catch (err) {

            console.error(err);

        }

    };

    const formatDate = (date) => {

        if (!date) return "-";

        try {

            return new Date(date).toLocaleString("vi-VN");

        }
        catch {

            return "-";

        }

    };

    return (

        <div className="ticket-page">
            <div className="ticket-list">

                <h2>Quản lý yêu cầu</h2>

                <table>

                    <thead>

                        <tr>

                            <th>Mã</th>

                            <th>Chủ đề</th>

                            <th>Danh mục</th>

                            <th>Ưu tiên</th>

                            <th>Trạng thái</th>

                            <th>Cập nhật</th>

                        </tr>

                    </thead>

                    <tbody>

                        {

                            tickets.length === 0 ?

                                <tr>

                                    <td colSpan={6} className="empty">

                                        Không có dữ liệu.

                                    </td>

                                </tr>

                                :

                                tickets.map(ticket => (

                                    <tr

                                        key={ticket.ticketId}

                                        onClick={() => loadTicket(ticket.ticketId)}

                                        className={
                                            selectedTicket?.ticketId === ticket.ticketId
                                                ? "active-row"
                                                : ""
                                        }

                                    >

                                        <td>{ticket.ticketId}</td>

                                        <td>{ticket.subject}</td>

                                        <td>{ticket.category}</td>

                                        <td>

                                            <span
                                                className={`priority ${
                                                    ticket.priority
                                                        .toLowerCase()
                                                        .replace(/\s+/g, "-")
                                                }`}
                                            >

                                                {

                                                    priorityMap[
                                                    (ticket.priority || "").toUpperCase()
                                                    ] || ticket.priority

                                                }

                                            </span>

                                        </td>

                                        <td>

                                            <span
                                                className={`status ${
                                                    ticket.status
                                                        .toLowerCase()
                                                        .replace(/\s+/g, "-")
                                                }`}
                                            >

                                                {

                                                    statusMap[ticket.status]
                                                    || ticket.status

                                                }

                                            </span>

                                        </td>

                                        <td>

                                            {

                                                formatDate(
                                                    ticket.updated_at ||
                                                    ticket.updatedAt
                                                )

                                            }

                                        </td>

                                    </tr>

                                ))

                        }

                    </tbody>

                </table>

            </div>

            {/* ========================= */}
            {/* CHI TIẾT */}
            {/* ========================= */}

            <div className="ticket-detail">

                {

                    selectedTicket ?

                        <>

                            <h2>Chi tiết yêu cầu</h2>

                            <p>

                                <strong>Khách hàng:</strong>

                                {selectedTicket.fullName}

                            </p>

                            <p>

                                <strong>Email:</strong>

                                {selectedTicket.email}

                            </p>

                            <p>

                                <strong>Chủ đề:</strong>

                                {selectedTicket.subject}

                            </p>

                            <p>

                                <strong>Danh mục:</strong>

                                {

                                    selectedTicket.category

                                }

                            </p>

                            <p>

                                <strong>Mức ưu tiên:</strong>

                                {

                                    priorityMap[
                                    (selectedTicket.priority || "").toUpperCase()
                                    ] || selectedTicket.priority

                                }

                            </p>

                            <p>

                                <strong>Trạng thái:</strong>

                                {

                                    statusMap[selectedTicket.status]
                                    || selectedTicket.status

                                }

                            </p>

                            <p>

                                <strong>Bộ phận:</strong>

                                {selectedTicket.queue || "-"}

                            </p>

                            <div className="detail-box">

                                <h4>Nội dung yêu cầu</h4>

                                <p>

                                    {

                                        selectedTicket.requestDetail

                                    }

                                </p>

                            </div>

                            <div className="detail-box">

                                <h4>Câu trả lời hiện tại</h4>

                                <p>

                                    {

                                        selectedTicket.answer
                                        || "Chưa có."

                                    }

                                </p>

                            </div>

                            {

                                selectedTicket.status === "Chuyển nhân viên" &&

                                <>

                                    <textarea

                                        rows={6}

                                        placeholder="Nhập phản hồi..."

                                        value={reply}

                                        onChange={(e) =>

                                            setReply(e.target.value)

                                        }

                                    />

                                    <button
                                        className="resolve-btn"
                                        onClick={resolveTicket}
                                        disabled={saving}
                                    >
                                        {saving ? "Đang cập nhật..." : "Hoàn thành xử lý"}
                                    </button>

                                </>

                            }

                        </>

                        :

                        <div className="no-ticket">

                            <h3>

                                Hãy chọn một yêu cầu ở danh sách bên trái.

                            </h3>

                        </div>

                }

            </div>

        </div>

    );

}