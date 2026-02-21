# library_app.py
import mystreamlit as st
import pandas as pd
import datetime
import qrcode
from PIL import Image


# -------------------- Boot / State --------------------
st.set_page_config(page_title="NexGen Library (Admin)", page_icon="📚", layout="wide")

def boot_state():
    if "students" not in st.session_state:
        st.session_state.students = [
            {"id": 1, "name": "Rohan Mehta", "contact": "9876543210", "address": "Delhi"},
            {"id": 2, "name": "Priya Sharma", "contact": "9123456780", "address": "Mumbai"},
            {"id": 3, "name": "Aditya Verma", "contact": "9988776655", "address": "Kolkata"},
            {"id": 4, "name": "Simran Kaur", "contact": "9090909090", "address": "Chandigarh"},
            {"id": 5, "name": "Aniket Joshi", "contact": "8001234567", "address": "Pune"},
            {"id": 6, "name": "Neha Gupta", "contact": "7001234567", "address": "Bangalore"},
        ]
    if "books" not in st.session_state:
        # title -> dict of copies and price
        st.session_state.books = {
            "Python Programming": {"copies": 3, "price": 100},
            "Machine Learning Essentials": {"copies": 3, "price": 120},
            "Data Science Handbook": {"copies": 2, "price": 110},
            "Deep Learning with TensorFlow": {"copies": 2, "price": 150},
            "Database Management Systems": {"copies": 3, "price": 90},
            "Cloud Computing Fundamentals": {"copies": 2, "price": 95},
        }
    if "requests" not in st.session_state:
        # requests: list of {req_id, student_id, student_name, book, months, created_at, status}
        st.session_state.requests = []
    if "payments" not in st.session_state:
        # payments: list of {pid, student_id, student_name, book, months, amount, status(Pending/Paid/Cancelled), created_at, method, tx_id}
        st.session_state.payments = []
    if "rentals" not in st.session_state:
        # rentals: list of {rid, student_id, student_name, book, rent_date, due_date, months, tx_id, amount, method, returned}
        st.session_state.rentals = []
    if "counters" not in st.session_state:
        st.session_state.counters = {"req":1, "pid":1, "rid":1, "tx":1}

boot_state()

# -------------------- Helpers --------------------
def active_rentals_for_book(title: str) -> int:
    return sum(1 for r in st.session_state.rentals if r["book"] == title and not r["returned"])

def available_copies(title: str) -> int:
    total = st.session_state.books.get(title, {}).get("copies", 0)
    return max(0, total - active_rentals_for_book(title))

def gen_id(kind: str) -> str:
    idx = st.session_state.counters[kind]
    st.session_state.counters[kind] += 1
    prefix = {"req":"REQ","pid":"PID","rid":"RID","tx":"LIBPAY"}.get(kind, "") 
    if kind == "tx":
        date = datetime.date.today().strftime("%Y%m%d")
        return f"{prefix}{date}{idx:03d}"
    return f"{prefix}{idx:03d}"

def student_map():
    return {s["id"]: s for s in st.session_state.students}

def student_name_by_id(sid):
    s = student_map().get(sid)
    return s["name"] if s else "Unknown"

def book_list_for_select():
    return [t for t in st.session_state.books.keys()]

# -------------------- Styling small helpers --------------------
def badge(text, color="#16a34a"):
    return f"<span style='background:{color};color:white;padding:6px 10px;border-radius:8px;font-weight:700'>{text}</span>"

# -------------------- Header --------------------
st.markdown("<h1 style='text-align:center;color:#0b5ed7;'>📚 NexGen Library — Admin</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;font-weight:600;color:#555;'>Manage requests, payments, rentals, returns, and your catalog</p>", unsafe_allow_html=True)
st.write("---")

# -------------------- Top metrics --------------------
col1,col2,col3,col4 = st.columns(4)
with col1:
    st.metric("👩‍🎓 Students", len(st.session_state.students))
with col2:
    st.metric("📚 Titles", len(st.session_state.books))
with col3:
    st.metric("📦 Total Copies", sum(v["copies"] for v in st.session_state.books.values()))
with col4:
    st.metric("📝 Active Rentals", sum(1 for r in st.session_state.rentals if not r["returned"]))

st.write("")

# -------------------- Sidebar navigation --------------------
menu = ["Home","Requests","Payments","Rentals (Active)","Return Book","Books","Students","Add Data"]
choice = st.sidebar.radio("Navigation", menu, index=menu.index("Home"))

# -------------------- Quick Action buttons on Home --------------------
if choice == "Home":
    st.subheader("⚡ Quick Actions")
    a,b,c = st.columns(3)
    if a.button("📥 Requests"):
        choice = "Requests"
    if b.button("💳 Payments"):
        choice = "Payments"
    if c.button("📖 Rentals (Active)"):
        choice = "Rentals (Active)"
    d,e,f = st.columns(3)
    if d.button("📗 Return Book"):
        choice = "Return Book"
    if e.button("📚 Books"):
        choice = "Books"
    if f.button("👩‍🎓 Students"):
        choice = "Students"
    st.write("")
    st.markdown("### Recent activity")
    # show last 5 payments/rentals/requests
    recent = st.session_state.payments[-5:] + st.session_state.rentals[-5:] + st.session_state.requests[-5:]
    if recent:
        st.write("Last actions (sample):")
        for act in (st.session_state.payments[-3:]+st.session_state.rentals[-3:]+st.session_state.requests[-3:]):
            st.write(act)
    else:
        st.info("No recent activity yet. Use the Quick Actions to start.")

# override navigation if quick action clicked
st.session_state.page = choice

# -------------------- Requests page --------------------
if st.session_state.page == "Requests":
    st.header("📥 Book Requests (Students request a book)")
    reqs = st.session_state.requests
    if not reqs:
        st.info("No requests yet. Students will create requests from Rent page (request creates a Request).")
    else:
        df = pd.DataFrame(reqs)
        # show table
        st.dataframe(df[["req_id","student_id","student_name","book","months","created_at","status"]].rename(columns=str.title), use_container_width=True)

        st.markdown("### Actions on Requests")
        pending = [r for r in reqs if r["status"]=="Requested"]
        if not pending:
            st.info("No pending requests to act on.")
        else:
            for r in pending:
                st.markdown(f"**{r['req_id']}** — {r['student_name']} requested **{r['book']}** for {r['months']} month(s).")
                col1,col2 = st.columns([1,1])
                with col1:
                    if st.button(f"Approve {r['req_id']}", key=f"approve_{r['req_id']}"):
                        # create payment pending
                        pid = gen_id("pid")
                        amt = st.session_state.books[r["book"]]["price"] * r["months"]
                        payment = {
                            "pid": pid,
                            "student_id": r["student_id"],
                            "student_name": r["student_name"],
                            "book": r["book"],
                            "months": r["months"],
                            "amount": amt,
                            "status": "Pending",
                            "created_at": datetime.date.today().isoformat(),
                            "method": None,
                            "tx_id": None,
                            "req_id": r["req_id"]
                        }
                        st.session_state.payments.append(payment)
                        # update request status
                        for rr in st.session_state.requests:
                            if rr["req_id"] == r["req_id"]:
                                rr["status"] = "Approved - Payment Pending"
                                break
                        st.success(f"Approved {r['req_id']}. Payment PID {pid} created (Pending).")
                        st.experimental_rerun()
                with col2:
                    if st.button(f"Reject {r['req_id']}", key=f"reject_{r['req_id']}"):
                        # mark request rejected (or remove)
                        st.session_state.requests = [x for x in st.session_state.requests if x["req_id"] != r["req_id"]]
                        st.success(f"Rejected {r['req_id']} and removed the request.")
                        st.experimental_rerun()

# -------------------- Payments page --------------------
# -------------------- Payments page --------------------
if st.session_state.page == "Payments":
    st.header("💳 Payments (Pending & History)")

    if not st.session_state.payments:
        st.info("No payments (pending or completed).")
    else:
        dfp = pd.DataFrame(st.session_state.payments)
        st.dataframe(
            dfp[["pid","student_name","book","months","amount","status","created_at","method","tx_id"]]
            .rename(columns=str.title),
            use_container_width=True
        )

        # Process pending payments
        pending = [p for p in st.session_state.payments if p["status"]=="Pending"]
        if pending:
            st.markdown("### Process Pending Payment")
            option_labels = [f"{p['pid']} — {p['student_name']} — {p['book']} — ₹{p['amount']}" for p in pending]
            sel = st.selectbox("Select pending payment", option_labels, key="pending_select")
            p = pending[option_labels.index(sel)]

            # Payment method selection
            method = st.radio(
                "Payment method",
                ["UPI","Credit Card","Debit Card","NetBanking"],
                index=0,
                horizontal=True,
                key="pay_method"
            )

            # Initialize variables
            card_number, cvv, nb_user, nb_pass = None, None, None, None
            manual_amount = float(p['amount'])

            # ----------------- UPI Payment -----------------
            if method == "UPI":
                import qrcode, io, urllib.parse

                upi_id = "8307756065@ybl"
                payee_name = "Meghav Mittal"
                note = f"Library Payment PID:{p['pid']} Student:{p['student_name']}"

                # URL encode
                payee_name_enc = urllib.parse.quote(payee_name)
                note_enc = urllib.parse.quote(note)

                # UPI URL without fixed amount
                upi_url = f"upi://pay?pa={upi_id}&pn={payee_name_enc}&cu=INR&tn={note_enc}"

                # Generate QR
                qr_img = qrcode.make(upi_url)
                buf = io.BytesIO()
                qr_img.save(buf, format="PNG")
                qr_bytes = buf.getvalue()
                st.image(qr_bytes, caption="Scan to pay via UPI (enter amount manually in your app)", use_container_width=True)

                # Manual amount input
                manual_amount = st.number_input(
                    "Enter amount received",
                    min_value=1.0,
                    value=float(p['amount']),
                    step=1.0
                )

            # ----------------- Credit/Debit Card Payment -----------------
            elif method in ["Credit Card", "Debit Card"]:
                st.subheader(f"{method} Details")
                card_number = st.text_input("Card Number (12 digits)", max_chars=12)
                cvv = st.text_input("CVV (3 digits)", type="password", max_chars=3)
                manual_amount = float(p['amount'])

            # ----------------- NetBanking Payment -----------------
            elif method == "NetBanking":
                st.subheader("NetBanking Login")
                nb_user = st.text_input("User ID")
                nb_pass = st.text_input("Password", type="password")
                manual_amount = float(p['amount'])

            # ----------------- Actions -----------------
            col1, col2 = st.columns([1,1])

            with col1:
                if st.button("Mark as Paid"):
                    # Validation
                    if method in ["Credit Card","Debit Card"]:
                        if not (card_number and len(card_number)==12 and card_number.isdigit()):
                            st.error("Enter a valid 12-digit card number.")
                            st.stop()
                        if not (cvv and len(cvv)==3 and cvv.isdigit()):
                            st.error("Enter a valid 3-digit CVV.")
                            st.stop()
                    elif method == "NetBanking":
                        if not (nb_user and nb_pass):
                            st.error("Enter valid NetBanking credentials.")
                            st.stop()
                    elif method == "UPI":
                        if not (manual_amount and manual_amount > 0):
                            st.error("Enter a valid amount received.")
                            st.stop()

                    # Generate transaction ID
                    tx = gen_id("tx")

                    # Update payment record
                    for pay in st.session_state.payments:
                        if pay["pid"] == p["pid"]:
                            pay["status"] = "Paid"
                            pay["method"] = method
                            pay["tx_id"] = tx
                            pay["amount"] = manual_amount  # update to manual amount
                            break

                    # Create rental
                    rid = gen_id("rid")
                    rent_date = datetime.date.today()
                    due_date = rent_date + datetime.timedelta(days=30*p["months"])
                    rental = {
                        "rid": rid,
                        "student_id": p["student_id"],
                        "student_name": p["student_name"],
                        "book": p["book"],
                        "rent_date": rent_date.isoformat(),
                        "due_date": due_date.isoformat(),
                        "months": p["months"],
                        "tx_id": tx,
                        "amount": manual_amount,
                        "method": method,
                        "returned": False
                    }
                    st.session_state.rentals.append(rental)
                    st.success(f"Payment {p['pid']} marked Paid (TX {tx}) with amount ₹{manual_amount}. Rental {rid} created.")
                    st.experimental_rerun()

            with col2:
                if st.button("Cancel Payment"):
                    # Cancel payment
                    for pay in st.session_state.payments:
                        if pay["pid"] == p["pid"]:
                            pay["status"] = "Cancelled"
                            break
                    # Revert request status if linked
                    if p.get("req_id"):
                        for rr in st.session_state.requests:
                            if rr["req_id"] == p["req_id"]:
                                rr["status"] = "Requested"
                                break
                    st.success(f"Payment {p['pid']} cancelled.")
                    st.experimental_rerun()


# -------------------- Rentals page --------------------
if st.session_state.page == "Rentals (Active)":
    st.header("📑 Active Rentals")
    if not st.session_state.rentals:
        st.info("No rentals yet.")
    else:
        df = pd.DataFrame(st.session_state.rentals)
        st.dataframe(df[[k for k in df.columns if k in ["rid","student_name","book","rent_date","due_date","months","tx_id","amount","method","returned"]]].rename(columns=str.title), use_container_width=True)

# -------------------- Return Book --------------------
if st.session_state.page == "Return Book":
    st.header("📗 Return Book")
    open_rentals = [r for r in st.session_state.rentals if not r["returned"]]
    if not open_rentals:
        st.info("No active rentals to return.")
    else:
        labels = [f"{r['rid']} — {r['book']} (by {r['student_name']}) — Due {r['due_date']}" for r in open_rentals]
        sel = st.selectbox("Select rental to return", labels)
        if st.button("Confirm Return"):
            rid = sel.split(" — ")[0]
            for r in st.session_state.rentals:
                if r["rid"] == rid:
                    r["returned"] = True
                    st.success(f"Returned {r['book']} from {r['student_name']}. Availability will update.")
                    break
            st.experimental_rerun()

# -------------------- Books page (with Delete) --------------------
if st.session_state.page == "Books":
    st.header("📚 Books Catalog")
    table = []
    for title, info in st.session_state.books.items():
        avail = available_copies(title)
        status = "Available" if avail>0 else "Unavailable"
        table.append({"Title": title, "Total Copies": info["copies"], "Available": avail, "Price(₹/month)": info["price"], "Status": status})
    df_books = pd.DataFrame(table)
    st.dataframe(df_books, use_container_width=True)

    st.markdown("### Manage Catalog")
    cols = st.columns([3,1,1])
    with cols[0]:
        to_delete = st.selectbox("Select Book to Delete", ["(none)"] + list(st.session_state.books.keys()))
    with cols[1]:
        if st.button("Delete Book"):
            if to_delete=="(none)":
                st.warning("Select a book first.")
            else:
                # check active rentals
                if any(r for r in st.session_state.rentals if r["book"]==to_delete and not r["returned"]):
                    st.error("Cannot delete: There are active rentals for this book.")
                else:
                    del st.session_state.books[to_delete]
                    st.success(f"Deleted book '{to_delete}'.")
                    st.experimental_rerun()
    with cols[2]:
        # Add new book form
        if st.button("Add New Book"):
            st.session_state.page = "Add Data"; st.experimental_rerun()

# -------------------- Students page (with Delete) --------------------
if st.session_state.page == "Students":
    st.header("👩‍🎓 Students")
    dfs = pd.DataFrame(st.session_state.students)
    st.dataframe(dfs.rename(columns=str.title), use_container_width=True)

    st.markdown("### Manage Students")
    c1,c2 = st.columns([3,1])
    with c1:
        sid_options = ["(none)"] + [f"{s['id']} - {s['name']}" for s in st.session_state.students]
        sel_s = st.selectbox("Select student to delete", sid_options)
    with c2:
        if st.button("Delete Student"):
            if sel_s=="(none)":
                st.warning("Select a student.")
            else:
                sid = int(sel_s.split(" - ")[0])
                # prevent deletion if student has active rentals
                if any(r for r in st.session_state.rentals if r["student_id"]==sid and not r["returned"]):
                    st.error("Cannot delete: Student has active rentals.")
                else:
                    st.session_state.students = [s for s in st.session_state.students if s["id"]!=sid]
                    st.success("Student deleted.")
                    st.experimental_rerun()

# -------------------- Add Data page --------------------
if st.session_state.page == "Add Data":
    st.header("➕ Add Data")
    choice2 = st.selectbox("Add", ["Student","Book"])
    if choice2=="Student":
        with st.form("add_student"):
            name = st.text_input("Name")
            contact = st.text_input("Contact")
            address = st.text_input("Address")
            ok = st.form_submit_button("Add Student")
            if ok:
                if not name.strip():
                    st.error("Enter a valid name.")
                else:
                    new_id = max([s["id"] for s in st.session_state.students] or [0]) + 1
                    st.session_state.students.append({"id":new_id,"name":name.strip(),"contact":contact.strip(),"address":address.strip()})
                    st.success(f"Student '{name}' added (ID {new_id}).")
                    st.experimental_rerun()
    else:
        with st.form("add_book"):
            title = st.text_input("Book Title")
            copies = st.number_input("Copies", min_value=1, value=1)
            price = st.number_input("Price per month (₹)", min_value=10, value=100)
            ok = st.form_submit_button("Add Book")
            if ok:
                title = title.strip()
                if not title:
                    st.error("Enter a valid title.")
                else:
                    cur = st.session_state.books.get(title)
                    if cur:
                        st.session_state.books[title]["copies"] = cur["copies"] + copies
                        st.session_state.books[title]["price"] = price
                        st.success(f"Updated '{title}'. Total copies: {st.session_state.books[title]['copies']}")
                    else:
                        st.session_state.books[title] = {"copies": copies, "price": price}
                        st.success(f"Added '{title}' with {copies} copies.")
                    st.experimental_rerun()

# -------------------- Rent (Student view) -> create request --------------------
# Provide a simplified "student request" form accessible via Home quick actions or separate link.
# For demo/admin, include a small block to simulate student making a request:
st.write("---")
st.markdown("### Quick: Create a Request (simulate student request) — only for demo")
with st.form("make_request"):
    sid_map = {f"{s['id']} - {s['name']}": s["id"] for s in st.session_state.students}
    sel_st = st.selectbox("Student", ["(select)"] + list(sid_map.keys()))
    sel_book = st.selectbox("Book", ["(select)"] + book_list_for_select())
    months = st.number_input("Months", min_value=1, value=1)
    submit_req = st.form_submit_button("Create Request")
    if submit_req:
        if sel_st=="(select)" or sel_book=="(select)":
            st.error("Select student and book.")
        else:
            sid = sid_map[sel_st]
            req_id = gen_id("req")
            req = {
                "req_id": req_id,
                "student_id": sid,
                "student_name": student_name_by_id(sid),
                "book": sel_book,
                "months": months,
                "created_at": datetime.date.today().isoformat(),
                "status": "Requested"
            }
            st.session_state.requests.append(req)
            st.success(f"Request {req_id} created for {req['student_name']} → {sel_book}. Admin will review in Requests tab.")
            st.experimental_rerun()

# -------------------- Footer --------------------
st.write("")
st.markdown("<small style='color:gray;'>Note: This demo stores data in-memory (session). To persist permanently connect a DB.</small>", unsafe_allow_html=True)
