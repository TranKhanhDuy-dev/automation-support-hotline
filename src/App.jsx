import { useState } from "react";

import SupportForm from "./components/SupportForm";
import TicketManagement from "./components/TicketManagement";

import "./App.css";

function App() {

    const [tab, setTab] = useState("customer");

    return (
        <div className="app">

            <div className="top-bar">

                <button
                    className={tab === "customer" ? "active" : ""}
                    onClick={() => setTab("customer")}
                >
                    Customer Support
                </button>

                <button
                    className={tab === "ticket" ? "active" : ""}
                    onClick={() => setTab("ticket")}
                >
                    Ticket Management
                </button>

            </div>

            <div className="content">

                {tab === "customer" ? (
                    <SupportForm />
                ) : (
                    <TicketManagement />
                )}

            </div>

        </div>
    );
}

export default App;