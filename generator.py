from tkinter import *
from tkinter import messagebox, ttk
from fpdf import FPDF
import datetime
import random
import os
import json

# ----------------------- MAIN WINDOW -----------------------
root = Tk()
root.title("Freelancer Invoice Generator")
root.geometry("800x700")
root.config(bg="#f8f9fa")

# ----------------------- VARIABLES -----------------------
invoice_no = StringVar()
invoice_no.set("INV-" + str(random.randint(1000, 9999)))
date = StringVar()
date.set(datetime.date.today().strftime("%d-%m-%Y"))

client_name = StringVar()
client_email = StringVar()
project_desc = StringVar()
qty = StringVar()
rate = StringVar()
subtotal = StringVar()
tax = StringVar()
total = StringVar()

# ----------------------- FUNCTIONS -----------------------
items = []  # store items (desc, qty, rate, amount)
DATA_FILE = "invoices.json"

def load_invoices():
    """Load saved invoices from JSON file"""
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        try:
            return json.load(f)
        except:
            return []

def save_invoice_record(record):
    """Save invoice record to JSON file"""
    data = load_invoices()
    data.append(record)
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def add_item():
    if project_desc.get() == "" or qty.get() == "" or rate.get() == "":
        messagebox.showwarning("Input Error", "Please fill all fields before adding.")
        return
    try:
        q = int(qty.get())
        r = float(rate.get())
        amount = q * r
        items.append((project_desc.get(), q, r, amount))
        project_list.insert(END, f"{project_desc.get()} - Qty: {q}, Rate: {r}, Amount: {amount}")
        project_desc.set("")
        qty.set("")
        rate.set("")
        update_total()
    except ValueError:
        messagebox.showerror("Invalid Input", "Quantity and Rate must be numeric values.")

def update_total():
    sub = sum(item[3] for item in items)
    gst = sub * 0.18  # 18% tax
    grand_total = sub + gst
    subtotal.set(f"{sub:.2f}")
    tax.set(f"{gst:.2f}")
    total.set(f"{grand_total:.2f}")

def clear_all():
    client_name.set("")
    client_email.set("")
    project_desc.set("")
    qty.set("")
    rate.set("")
    subtotal.set("")
    tax.set("")
    total.set("")
    Text_addr.delete("1.0", END)
    items.clear()
    project_list.delete(0, END)
    invoice_no.set("INV-" + str(random.randint(1000, 9999)))
    messagebox.showinfo("Cleared", "All fields have been cleared!")

def generate_pdf():
    # Get address from Text widget
    addr = Text_addr.get("1.0", END).strip()

    # Validate all required fields
    if client_name.get().strip() == "" or client_email.get().strip() == "" or addr == "" or len(items) == 0:
        messagebox.showerror("Missing Info", "Please fill all required details and add items.")
        return

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(200, 10, txt="FREELANCER INVOICE", ln=True, align="C")

    pdf.set_font("Arial", "", 12)
    pdf.cell(100, 10, txt=f"Invoice No: {invoice_no.get()}", ln=True)
    pdf.cell(100, 10, txt=f"Date: {date.get()}", ln=True)

    pdf.cell(100, 10, txt=f"Client Name: {client_name.get()}", ln=True)
    pdf.cell(100, 10, txt=f"Client Email: {client_email.get()}", ln=True)
    pdf.multi_cell(0, 10, txt=f"Client Address: {addr}", align="L")
    pdf.ln(5)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(80, 10, "Description", 1)
    pdf.cell(30, 10, "Qty", 1)
    pdf.cell(40, 10, "Rate", 1)
    pdf.cell(40, 10, "Amount", 1)
    pdf.ln()

    pdf.set_font("Arial", "", 12)
    for desc, q, r, amt in items:
        pdf.cell(80, 10, desc, 1)
        pdf.cell(30, 10, str(q), 1)
        pdf.cell(40, 10, f"{r:.2f}", 1)
        pdf.cell(40, 10, f"{amt:.2f}", 1)
        pdf.ln()

    pdf.cell(150, 10, "Subtotal", 1)
    pdf.cell(40, 10, f"{subtotal.get()}", 1, ln=True)
    pdf.cell(150, 10, "Tax (18%)", 1)
    pdf.cell(40, 10, f"{tax.get()}", 1, ln=True)
    pdf.cell(150, 10, "Total", 1)
    pdf.cell(40, 10, f"{total.get()}", 1, ln=True)

    pdf.ln(10)
    pdf.cell(200, 10, txt="Thank you for your business!", ln=True, align="C")

    # Automatically create folder for invoices
    os.makedirs("invoices", exist_ok=True)
    filename = f"invoices/Invoice_{invoice_no.get()}.pdf"
    pdf.output(filename)

    # Save record
    record = {
        "invoice_no": invoice_no.get(),
        "date": date.get(),
        "client_name": client_name.get(),
        "client_email": client_email.get(),
        "client_address": addr,
        "total": total.get()
    }
    save_invoice_record(record)

    messagebox.showinfo("Invoice Generated", f"Invoice saved as {filename}")
    os.startfile(filename)

def view_invoices():
    data = load_invoices()
    if not data:
        messagebox.showinfo("No Records", "No invoices found yet.")
        return

    top = Toplevel(root)
    top.title("Past Invoices")
    top.geometry("600x400")
    top.config(bg="#f8f9fa")

    cols = ("Invoice No", "Date", "Client Name", "Total")
    tree = ttk.Treeview(top, columns=cols, show="headings", height=15)
    for col in cols:
        tree.heading(col, text=col)
        tree.column(col, width=140, anchor=CENTER)

    for inv in data:
        tree.insert("", END, values=(inv["invoice_no"], inv["date"], inv["client_name"], inv["total"]))

    tree.pack(fill=BOTH, expand=True, padx=10, pady=10)

# ----------------------- UI DESIGN -----------------------
title = Label(root, text="🧾 Freelancer Invoice Generator", font=("Helvetica", 18, "bold"), bg="#343a40", fg="white", pady=10)
title.pack(fill=X)

frame1 = Frame(root, bg="#f8f9fa", pady=10)
frame1.pack(fill=X)

Label(frame1, text="Client Name:", font=("Arial", 12), bg="#f8f9fa").grid(row=0, column=0, sticky="w", padx=10)
Entry(frame1, textvariable=client_name, width=30).grid(row=0, column=1)

Label(frame1, text="Client Email:", font=("Arial", 12), bg="#f8f9fa").grid(row=0, column=2, sticky="w", padx=10)
Entry(frame1, textvariable=client_email, width=30).grid(row=0, column=3)

Label(frame1, text="Client Address:", font=("Arial", 12), bg="#f8f9fa").grid(row=1, column=0, sticky="nw", padx=10)
Text_addr = Text(frame1, width=60, height=3)
Text_addr.grid(row=1, column=1, columnspan=3, pady=5)

Label(frame1, text="Invoice No:", font=("Arial", 12), bg="#f8f9fa").grid(row=2, column=0, padx=10, sticky="w")
Entry(frame1, textvariable=invoice_no, width=20, state="readonly").grid(row=2, column=1, sticky="w")

Label(frame1, text="Date:", font=("Arial", 12), bg="#f8f9fa").grid(row=2, column=2, padx=10, sticky="w")
Entry(frame1, textvariable=date, width=20, state="readonly").grid(row=2, column=3, sticky="w")

# ---------- ITEMS FRAME ----------
frame2 = Frame(root, bg="#f1f3f4", pady=10, padx=10)
frame2.pack(fill=X, pady=10)

Label(frame2, text="Description", font=("Arial", 12, "bold"), bg="#f1f3f4").grid(row=0, column=0)
Label(frame2, text="Qty", font=("Arial", 12, "bold"), bg="#f1f3f4").grid(row=0, column=1)
Label(frame2, text="Rate", font=("Arial", 12, "bold"), bg="#f1f3f4").grid(row=0, column=2)

Entry(frame2, textvariable=project_desc, width=40).grid(row=1, column=0, padx=5)
Entry(frame2, textvariable=qty, width=10).grid(row=1, column=1, padx=5)
Entry(frame2, textvariable=rate, width=10).grid(row=1, column=2, padx=5)

Button(frame2, text="Add Item", command=add_item, bg="#007bff", fg="white", font=("Arial", 10, "bold")).grid(row=1, column=3, padx=10)

project_list = Listbox(root, width=90, height=8, font=("Courier New", 10))
project_list.pack(pady=10)

# ---------- TOTAL FRAME ----------
frame3 = Frame(root, bg="#f8f9fa")
frame3.pack(fill=X, pady=10)

Label(frame3, text="Subtotal:", font=("Arial", 12), bg="#f8f9fa").grid(row=0, column=0, padx=10)
Entry(frame3, textvariable=subtotal, width=15, state="readonly").grid(row=0, column=1)

Label(frame3, text="Tax (18%):", font=("Arial", 12), bg="#f8f9fa").grid(row=0, column=2, padx=10)
Entry(frame3, textvariable=tax, width=15, state="readonly").grid(row=0, column=3)

Label(frame3, text="Total:", font=("Arial", 12, "bold"), bg="#f8f9fa").grid(row=0, column=4, padx=10)
Entry(frame3, textvariable=total, width=15, state="readonly", font=("Arial", 12, "bold")).grid(row=0, column=5)

# ---------- BUTTONS ----------
frame4 = Frame(root, bg="#f8f9fa", pady=10)
frame4.pack()

Button(frame4, text="Generate PDF", command=generate_pdf, bg="#28a745", fg="white", font=("Arial", 12, "bold")).grid(row=0, column=0, padx=10)
Button(frame4, text="Clear All", command=clear_all, bg="#dc3545", fg="white", font=("Arial", 12, "bold")).grid(row=0, column=1, padx=10)
Button(frame4, text="View All Invoices", command=view_invoices, bg="#17a2b8", fg="white", font=("Arial", 12, "bold")).grid(row=0, column=2, padx=10)

root.mainloop()
