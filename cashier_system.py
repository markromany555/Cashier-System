import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime


conn = sqlite3.connect("cashier_full.mp4")
cursor = conn.cursor()


cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
id INTEGER PRIMARY KEY AUTOINCREMENT,
username TEXT UNIQUE,
password TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS products(
id INTEGER PRIMARY KEY AUTOINCREMENT,
name TEXT,
price REAL,
stock INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS sales(
id INTEGER PRIMARY KEY AUTOINCREMENT,
product TEXT,
price REAL,
qty INTEGER,
total REAL,
date TEXT
)
""")

conn.commit()

cursor.execute("SELECT * FROM users WHERE username='mark'")
if not cursor.fetchone():
    cursor.execute("INSERT INTO users(username,password) VALUES('mark','1234')")
    conn.commit()


def open_main_system():
    login_window.destroy()
    main_system()

def login():
    username = username_entry.get()
    password = password_entry.get()
    cursor.execute("SELECT * FROM users WHERE username=? AND password=?",(username,password))
    result = cursor.fetchone()
    if result:
        open_main_system()
    else:
        messagebox.showerror("Error","Wrong username or password")

login_window = tk.Tk()
login_window.title("Login - Cashier System")
login_window.geometry("300x150")

tk.Label(login_window,text="Username").pack()
username_entry = tk.Entry(login_window)
username_entry.pack()

tk.Label(login_window,text="Password").pack()
password_entry = tk.Entry(login_window, show="*")
password_entry.pack()

tk.Button(login_window,text="Login",command=login).pack(pady=10)


def main_system():
    window = tk.Tk()
    window.title("Advanced Cashier System")
    window.geometry("1000x600")

    frame_products = tk.LabelFrame(window,text="Products Management")
    frame_products.pack(fill="x", padx=10, pady=10)

    tk.Label(frame_products,text="Name").grid(row=0,column=0)
    name_entry = tk.Entry(frame_products)
    name_entry.grid(row=0,column=1)

    tk.Label(frame_products,text="Price").grid(row=0,column=2)
    price_entry = tk.Entry(frame_products)
    price_entry.grid(row=0,column=3)

    tk.Label(frame_products,text="Stock").grid(row=0,column=4)
    stock_entry = tk.Entry(frame_products)
    stock_entry.grid(row=0,column=5)

    def add_product():
        try:
            name = name_entry.get()
            price = float(price_entry.get())
            stock = int(stock_entry.get())
            cursor.execute("INSERT INTO products(name,price,stock) VALUES(?,?,?)",(name,price,stock))
            conn.commit()
            load_products()
            name_entry.delete(0,tk.END)
            price_entry.delete(0,tk.END)
            stock_entry.delete(0,tk.END)
        except Exception as e:
            messagebox.showerror("Error",str(e))

    def delete_product():
        selected = tree_products.selection()
        if not selected:
            return
        item = tree_products.item(selected)
        product_id = item["values"][0]
        cursor.execute("DELETE FROM products WHERE id=?",(product_id,))
        conn.commit()
        load_products()

    def update_product():
        selected = tree_products.selection()
        if not selected:
            return
        item = tree_products.item(selected)
        product_id = item["values"][0]
        try:
            name = name_entry.get()
            price = float(price_entry.get())
            stock = int(stock_entry.get())
            cursor.execute("UPDATE products SET name=?, price=?, stock=? WHERE id=?",(name,price,stock,product_id))
            conn.commit()
            load_products()
        except Exception as e:
            messagebox.showerror("Error",str(e))

    def load_products():
        for row in tree_products.get_children():
            tree_products.delete(row)
        cursor.execute("SELECT * FROM products")
        rows = cursor.fetchall()
        for r in rows:
            tree_products.insert("", "end", values=r)

    tk.Button(frame_products,text="Add",command=add_product).grid(row=0,column=6,padx=5)
    tk.Button(frame_products,text="Update",command=update_product).grid(row=0,column=7,padx=5)
    tk.Button(frame_products,text="Delete",command=delete_product).grid(row=0,column=8,padx=5)

    columns = ("ID","Name","Price","Stock")
    tree_products = ttk.Treeview(window,columns=columns,show="headings")
    for col in columns:
        tree_products.heading(col,text=col)
        tree_products.column(col,width=100)
    tree_products.pack(pady=10,fill="x")
    load_products()

    frame_invoice = tk.LabelFrame(window,text="Cashier / Invoice")
    frame_invoice.pack(fill="both",expand=True,padx=10,pady=10)

    tk.Label(frame_invoice,text="Quantity").grid(row=0,column=0)
    qty_entry = tk.Entry(frame_invoice)
    qty_entry.grid(row=0,column=1)

    def add_to_invoice():
        selected = tree_products.selection()
        if not selected:
            return
        item = tree_products.item(selected)
        name = item["values"][1]
        price = float(item["values"][2])
        stock = int(item["values"][3])
        qty = int(qty_entry.get())
        if qty > stock:
            messagebox.showerror("Error","Not enough stock")
            return
        total = price*qty
        cursor.execute("INSERT INTO sales(product,price,qty,total,date) VALUES(?,?,?,?,?)",(name,price,qty,total,datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        cursor.execute("UPDATE products SET stock=? WHERE id=?",(stock-qty,item["values"][0]))
        conn.commit()
        tree_invoice.insert("", "end", values=(name,price,qty,total))
        load_products()
        update_total()

    def clear_invoice():
        for row in tree_invoice.get_children():
            tree_invoice.delete(row)
        update_total()

    def update_total():
        total = 0
        for row in tree_invoice.get_children():
            total += float(tree_invoice.item(row)["values"][3])
        total_label.config(text=f"Total: {total}")

    tk.Button(frame_invoice,text="Add to Invoice",command=add_to_invoice).grid(row=0,column=2,padx=10)
    tk.Button(frame_invoice,text="Clear Invoice",command=clear_invoice).grid(row=0,column=3,padx=10)

    columns_invoice = ("Product","Price","Qty","Total")
    tree_invoice = ttk.Treeview(frame_invoice,columns=columns_invoice,show="headings")
    for col in columns_invoice:
        tree_invoice.heading(col,text=col)
        tree_invoice.column(col,width=150)
    tree_invoice.grid(row=1,column=0,columnspan=4,pady=10)

    total_label = tk.Label(frame_invoice,text="Total: 0",font=("Arial",16))
    total_label.grid(row=2,column=2,columnspan=2)

    def show_report():
        report_window = tk.Toplevel(window)
        report_window.title("Sales Report")
        columns_report = ("ID","Product","Price","Qty","Total","Date")
        tree_report = ttk.Treeview(report_window,columns=columns_report,show="headings")
        for col in columns_report:
            tree_report.heading(col,text=col)
            tree_report.column(col,width=120)
        tree_report.pack(fill="both",expand=True)
        cursor.execute("SELECT * FROM sales")
        rows = cursor.fetchall()
        for r in rows:
            tree_report.insert("", "end", values=r)

    tk.Button(window,text="Show Sales Report",command=show_report).pack(pady=10)

    window.mainloop()

login_window.mainloop()