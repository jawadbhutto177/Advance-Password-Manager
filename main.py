import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pyperclip
import random
import string
import json
import os
import pandas as pd
from security import Security
from database import Database

class PasswordManagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Password Manager")
        self.root.geometry("1000x700")
        self.root.configure(bg="#0F172A")
        
        self.db = Database()
        self.key = None
        self.master_password = None
        self.current_user = None
        
        # --- Theme Colors ---
        self.colors = {
            "bg": "#0F172A",      # Deep Navy
            "sidebar": "#1E293B", # Dark Slate
            "card": "#1E293B",
            "text": "#F8FAFC",
            "text_dim": "#94A3B8",
            "accent": "#3B82F6",  # Blue
            "success": "#10B981", # Emerald
            "warning": "#F59E0B", # Amber
            "danger": "#EF4444",  # Red
            "info": "#8B5CF6",    # Violet
            "border": "#334155"
        }
        
        # --- Styling ---
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Configure Treeview colors for Dark Mode
        self.style.configure("Treeview", 
                           background="#1E293B", 
                           foreground="#F8FAFC", 
                           rowheight=35, 
                           fieldbackground="#1E293B",
                           borderwidth=0,
                           font=("Segoe UI", 10))
        self.style.map("Treeview", background=[('selected', '#3B82F6')], foreground=[('selected', 'white')])
        self.style.configure("Treeview.Heading", 
                           font=("Segoe UI", 11, "bold"), 
                           background="#334155", 
                           foreground="#F8FAFC",
                           borderwidth=0)
        
        # Strength Meter Styles
        self.style.configure("Weak.Horizontal.TProgressbar", thickness=8, troughcolor="#334155", background=self.colors["danger"])
        self.style.configure("Medium.Horizontal.TProgressbar", thickness=8, troughcolor="#334155", background=self.colors["warning"])
        self.style.configure("Strong.Horizontal.TProgressbar", thickness=8, troughcolor="#334155", background=self.colors["success"])
        
        self.show_login_screen()

    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login_screen(self):
        self.clear_screen()
        # Login container
        login_container = tk.Frame(self.root, bg=self.colors["bg"])
        login_container.place(relx=0.5, rely=0.5, anchor="center")

        card = tk.Frame(login_container, padx=40, pady=40, bg=self.colors["sidebar"], 
                       highlightthickness=1, highlightbackground=self.colors["border"])
        card.pack()

        tk.Label(card, text="SECURE VAULT", font=("Segoe UI", 28, "bold"), bg=self.colors["sidebar"], fg=self.colors["accent"]).pack(pady=(0, 5))
        tk.Label(card, text="Advanced Multi-User Protection", font=("Segoe UI", 10), bg=self.colors["sidebar"], fg=self.colors["text_dim"]).pack(pady=(0, 30))
        
        tk.Label(card, text="USERNAME", font=("Segoe UI", 9, "bold"), bg=self.colors["sidebar"], fg=self.colors["text_dim"]).pack(anchor="w")
        self.user_ent = tk.Entry(card, width=30, font=("Segoe UI", 12), bg=self.colors["bg"], fg="white", 
                                insertbackground="white", bd=0, highlightthickness=1, highlightbackground=self.colors["border"])
        self.user_ent.pack(pady=(5, 20), ipady=10)
        self.user_ent.focus()

        tk.Label(card, text="MASTER PASSWORD", font=("Segoe UI", 9, "bold"), bg=self.colors["sidebar"], fg=self.colors["text_dim"]).pack(anchor="w")
        self.pass_entry = tk.Entry(card, show="*", width=30, font=("Segoe UI", 12), bg=self.colors["bg"], fg="white", 
                                  insertbackground="white", bd=0, highlightthickness=1, highlightbackground=self.colors["border"])
        self.pass_entry.pack(pady=(5, 30), ipady=10)
        
        btn_f = tk.Frame(card, bg=self.colors["sidebar"])
        btn_f.pack(fill="x")

        tk.Button(btn_f, text="UNLOCK", command=self.login, bg=self.colors["accent"], fg="white", 
                  font=("Segoe UI", 12, "bold"), bd=0, cursor="hand2", width=13).pack(side="left", ipady=10, padx=(0, 5))
        
        tk.Button(btn_f, text="REGISTER", command=self.register_user, bg=self.colors["success"], fg="white", 
                  font=("Segoe UI", 12, "bold"), bd=0, cursor="hand2", width=13).pack(side="left", ipady=10, padx=(5, 0))
        
        self.root.bind('<Return>', lambda e: self.login())

    def register_user(self):
        username = self.user_ent.get()
        pwd = self.pass_entry.get()
        
        if not username or not pwd:
            messagebox.showerror("Error", "Username and Password are required")
            return
            
        salt, pwd_hash = Security.hash_password(pwd)
        if self.db.register_user(username, pwd_hash, salt):
            messagebox.showinfo("Success", f"User '{username}' registered successfully!")
            self.login() # Auto-login after registration
        else:
            messagebox.showerror("Error", "Username already exists")

    def login(self):
        username = self.user_ent.get()
        pwd = self.pass_entry.get()
        
        if not username:
            messagebox.showerror("Error", "Please enter a username")
            return
            
        user_data = self.db.get_user_data(username)
        if user_data:
            stored_hash, salt = user_data
            if Security.verify_password(salt, stored_hash, pwd):
                self.current_user = username
                self.master_password = pwd
                self.key = Security.generate_key(pwd, salt)
                self.show_dashboard()
            else:
                messagebox.showerror("Error", "Incorrect Password")
        else:
            messagebox.showerror("Error", "User does not exist")

    def show_dashboard(self):
        self.clear_screen()
        self.root.unbind('<Return>')
        
        # --- Layout ---
        sidebar = tk.Frame(self.root, bg=self.colors["sidebar"], width=230)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        
        main_content = tk.Frame(self.root, bg=self.colors["bg"])
        main_content.pack(side="right", fill="both", expand=True)
        
        # --- Sidebar Header ---
        tk.Label(sidebar, text="VAULT PRO", font=("Segoe UI", 20, "bold"), bg=self.colors["sidebar"], fg=self.colors["accent"]).pack(pady=30)
        tk.Label(sidebar, text=f"LOGGED IN AS:", font=("Segoe UI", 8, "bold"), bg=self.colors["sidebar"], fg=self.colors["text_dim"]).pack()
        tk.Label(sidebar, text=f"{self.current_user.upper()}", font=("Segoe UI", 10, "bold"), bg=self.colors["sidebar"], fg="white").pack(pady=(0, 40))

        # --- Sidebar Navigation ---
        nav_buttons = [
            ("ADD ENTRY", self.add_entry, self.colors["success"]),
            ("UPDATE", self.update_entry, self.colors["warning"]),
            ("DELETE", self.delete_entry, self.colors["danger"]),
            ("COPY PWD", self.copy_password, self.colors["accent"]),
            ("CLEAR", self.clear_fields, self.colors["text_dim"])
        ]
        
        for text, cmd, col in nav_buttons:
            btn = tk.Button(sidebar, text=text, command=cmd, font=("Segoe UI", 9, "bold"), 
                           bg=self.colors["sidebar"], fg="white", bd=0, padx=20, pady=15, 
                           anchor="w", cursor="hand2")
            btn.pack(fill="x")
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=self.colors["bg"]))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=self.colors["sidebar"]))

        tk.Frame(sidebar, bg=self.colors["border"], height=1).pack(fill="x", pady=20, padx=20)
        
        data_buttons = [
            ("BACKUP JSON", self.backup_data, self.colors["info"]),
            ("RESTORE JSON", self.restore_data, self.colors["info"]),
            ("EXPORT EXCEL", self.export_to_excel, self.colors["accent"]),
            ("IMPORT EXCEL", self.import_from_excel, self.colors["success"]),
            ("LOGOUT", self.show_login_screen, self.colors["danger"])
        ]
        
        for text, cmd, col in data_buttons:
            btn = tk.Button(sidebar, text=text, command=cmd, font=("Segoe UI", 8, "bold"), 
                           bg=self.colors["sidebar"], fg=col, bd=0, padx=20, pady=10, 
                           anchor="w", cursor="hand2")
            btn.pack(fill="x")
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=self.colors["bg"]))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=self.colors["sidebar"]))

        # --- Main Content: Form ---
        form_panel = tk.Frame(main_content, bg=self.colors["bg"], padx=30, pady=20)
        form_panel.pack(fill="x")
        
        tk.Label(form_panel, text="CREDENTIALS VAULT", font=("Segoe UI", 14, "bold"), 
                 bg=self.colors["bg"], fg="white").pack(anchor="w", pady=(0, 20))
        
        grid_frame = tk.Frame(form_panel, bg=self.colors["bg"])
        grid_frame.pack(fill="x")
        
        fields = [("App Name", 0, 0), ("UserName", 0, 1), ("Email", 0, 2), 
                  ("Phone No", 1, 0), ("Password", 1, 1)]
        self.entries = {}
        
        for field, row, col in fields:
            cell = tk.Frame(grid_frame, bg=self.colors["bg"])
            cell.grid(row=row, column=col, padx=10, pady=10, sticky="we")
            
            tk.Label(cell, text=field.upper(), font=("Segoe UI", 8, "bold"), bg=self.colors["bg"], fg=self.colors["text_dim"]).pack(anchor="w")
            ent = tk.Entry(cell, font=("Segoe UI", 11), bg=self.colors["sidebar"], fg="white", 
                          insertbackground="white", bd=0, highlightthickness=1, highlightbackground=self.colors["border"])
            if field == "Password":
                ent.configure(show="*")
                ent.bind('<KeyRelease>', lambda e: self.update_strength_indicator())
            ent.pack(fill="x", ipady=8, pady=(5, 0))
            self.entries[field] = ent

        # --- Strength Meter in Main Content ---
        strength_box = tk.Frame(grid_frame, bg=self.colors["bg"])
        strength_box.grid(row=1, column=2, padx=10, pady=10, sticky="we")
        
        tk.Label(strength_box, text="SECURITY SCORE", font=("Segoe UI", 8, "bold"), 
                 bg=self.colors["bg"], fg=self.colors["text_dim"]).pack(anchor="w")
        
        self.strength_lbl = tk.Label(strength_box, text="PENDING", font=("Segoe UI", 9, "bold"), 
                                    bg=self.colors["bg"], fg=self.colors["text_dim"])
        self.strength_lbl.pack(side="left", pady=(5, 0))
        
        self.strength_bar = ttk.Progressbar(strength_box, length=120, mode='determinate', maximum=5, style="Weak.Horizontal.TProgressbar")
        self.strength_bar.pack(side="right", fill="x", expand=True, padx=(10, 0), pady=(8, 0))

        # --- Search Area ---
        search_panel = tk.Frame(main_content, bg=self.colors["bg"], padx=30)
        search_panel.pack(fill="x", pady=10)
        
        search_card = tk.Frame(search_panel, bg=self.colors["sidebar"], padx=15, 
                              highlightthickness=1, highlightbackground=self.colors["border"])
        search_card.pack(fill="x")
        
        tk.Label(search_card, text="🔍", font=("Segoe UI", 10), bg=self.colors["sidebar"], fg=self.colors["text_dim"]).pack(side="left")
        self.search_ent = tk.Entry(search_card, font=("Segoe UI", 11), bg=self.colors["sidebar"], fg="white", 
                                  insertbackground="white", bd=0)
        self.search_ent.pack(side="left", fill="x", expand=True, ipady=12, padx=10)
        self.search_ent.bind('<KeyRelease>', lambda e: self.refresh_table(self.search_ent.get()))

        # --- Table Area ---
        table_panel = tk.Frame(main_content, bg=self.colors["bg"], padx=30, pady=10)
        table_panel.pack(fill="both", expand=True)
        
        columns = ("ID", "App Name", "UserName", "Email", "Phone No", "Password")
        self.tree = ttk.Treeview(table_panel, columns=columns, show="headings", style="Treeview")
        
        for col in columns:
            self.tree.heading(col, text=col.upper())
            self.tree.column(col, width=100, anchor="center")
        
        scroll = ttk.Scrollbar(table_panel, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        
        self.tree.bind('<<TreeviewSelect>>', self.on_tree_select)
        self.refresh_table()

    def refresh_table(self, query=""):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        if query:
            rows = self.db.search_entries(query, self.current_user)
        else:
            rows = self.db.get_entries(self.current_user)
            
        for row in rows:
            # Decrypt password for display
            decrypted_pass = Security.decrypt(row[5], self.key) if self.key else "********"
            display_row = list(row)
            display_row[5] = decrypted_pass
            self.tree.insert("", "end", values=display_row)
        
    def update_strength_indicator(self):
        pwd = self.entries["Password"].get()
        score, label, color = Security.get_password_strength(pwd)
        self.strength_lbl.config(text=label, fg=color)
        self.strength_bar['value'] = score
        
        if label == "Weak":
            self.strength_bar.config(style="Weak.Horizontal.TProgressbar")
        elif label == "Medium":
            self.strength_bar.config(style="Medium.Horizontal.TProgressbar")
        elif label == "Strong":
            self.strength_bar.config(style="Strong.Horizontal.TProgressbar")
        else:
            self.strength_bar.config(style="Weak.Horizontal.TProgressbar")

    def on_tree_select(self, event):
        selected = self.tree.selection()
        if not selected: return
        item = self.tree.item(selected[0])
        values = item['values']
        
        self.entries["App Name"].delete(0, tk.END)
        self.entries["App Name"].insert(0, values[1])
        self.entries["UserName"].delete(0, tk.END)
        self.entries["UserName"].insert(0, values[2])
        self.entries["Email"].delete(0, tk.END)
        self.entries["Email"].insert(0, values[3])
        self.entries["Phone No"].delete(0, tk.END)
        self.entries["Phone No"].insert(0, values[4])
        self.entries["Password"].delete(0, tk.END)
        self.entries["Password"].insert(0, values[5])

    def add_entry(self):
        data = {k: v.get() for k, v in self.entries.items()}
        if not data["App Name"] or not data["Password"]:
            messagebox.showerror("Error", "App Name and Password are required")
            return
        
        if not messagebox.askyesno("Confirm", "Do you want to add this new entry?"):
            return

        encrypted_pass = Security.encrypt(data["Password"], self.key)
        self.db.add_entry(data["App Name"], data["UserName"], data["Email"], data["Phone No"], encrypted_pass, self.current_user)
        self.auto_backup()
        self.refresh_table()
        self.clear_fields()

    def update_entry(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an entry to update")
            return
        
        if not messagebox.askyesno("Confirm", "Are you sure you want to update this entry?"):
            return

        entry_id = self.tree.item(selected[0])['values'][0]
        data = {k: v.get() for k, v in self.entries.items()}
        
        encrypted_pass = Security.encrypt(data["Password"], self.key)
        self.db.update_entry(entry_id, data["App Name"], data["UserName"], data["Email"], data["Phone No"], encrypted_pass, self.current_user)
        self.auto_backup()
        self.refresh_table()
        messagebox.showinfo("Success", "Entry updated successfully")

    def delete_entry(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an entry to delete")
            return
        
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this entry?"):
            entry_id = self.tree.item(selected[0])['values'][0]
            self.db.delete_entry(entry_id, self.current_user)
            self.auto_backup()
            self.refresh_table()

    def clear_fields(self):
        for ent in self.entries.values():
            ent.delete(0, tk.END)

    def adjust_color(self, hex_color, amount):
        """Adjusts the brightness of a hex color."""
        hex_color = hex_color.lstrip('#')
        r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        r = max(0, min(255, r + amount))
        g = max(0, min(255, g + amount))
        b = max(0, min(255, b + amount))
        return f"#{r:02x}{g:02x}{b:02x}"

    def copy_password(self):
        pwd = self.entries["Password"].get()
        if pwd:
            pyperclip.copy(pwd)
            messagebox.showinfo("Copied", "Password copied to clipboard")

    def backup_data(self):
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON files", "*.json")])
        if not path: return
        
        entries = self.db.get_entries(self.current_user)
        data = []
        for row in entries:
            data.append({
                "app_name": row[1],
                "username": row[2],
                "email": row[3],
                "phone": row[4],
                "password": row[5] # Keep encrypted in backup
            })
            
        with open(path, "w") as f:
            json.dump(data, f, indent=4)
        messagebox.showinfo("Backup", f"Data backed up to {path}")

    def restore_data(self):
        path = filedialog.askopenfilename(filetypes=[("JSON files", "*.json")])
        if not path: return
        
        try:
            with open(path, "r") as f:
                data = json.load(f)
            
            for item in data:
                self.db.add_entry(item["app_name"], item["username"], item.get("email", ""), item.get("phone", ""), item["password"], self.current_user)
            
            self.refresh_table()
            messagebox.showinfo("Restore", "Data restored successfully")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to restore: {e}")

    def export_to_excel(self):
        path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel files", "*.xlsx")])
        if not path: return
        
        try:
            entries = self.db.get_entries(self.current_user)
            data = []
            for row in entries:
                decrypted_pass = Security.decrypt(row[5], self.key) if self.key else "********"
                data.append({
                    "Id": row[0],
                    "App Name": row[1],
                    "UserName": row[2],
                    "Email": row[3],
                    "Phone No": row[4],
                    "Password": decrypted_pass
                })
            
            df = pd.DataFrame(data)
            df.to_excel(path, index=False)
            messagebox.showinfo("Export", f"Data exported to {path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {e}")

    def import_from_excel(self):
        path = filedialog.askopenfilename(filetypes=[
            ("Excel files", "*.xlsx *.xls *.xlsm *.xlsb"),
            ("CSV files", "*.csv"),
            ("HTML files", "*.html *.htm"),
            ("All files", "*.*")
        ])
        if not path: return
        
        try:
            df = None
            # Strategy: Try different engines and formats
            
            # 1. Try standard Excel
            try:
                # Try with openpyxl (xlsx)
                df = pd.read_excel(path, engine='openpyxl')
            except:
                try:
                    # Try with xlrd (xls)
                    df = pd.read_excel(path, engine='xlrd')
                except:
                    try:
                        # Try with pyxlsb (xlsb)
                        df = pd.read_excel(path, engine='pyxlsb')
                    except Exception as e_excel:
                        # 2. Try CSV (many people rename .csv to .xls)
                        try:
                            df = pd.read_csv(path)
                        except:
                            # 3. Try HTML (many "Excel" exports are actually HTML tables)
                            try:
                                dfs = pd.read_html(path)
                                if dfs: df = dfs[0]
                            except:
                                # If everything fails, report the original Excel error
                                error_msg = str(e_excel)
                                if "OLE2 compound document" in error_msg:
                                    messagebox.showerror("Error", "This file is in an incompatible OLE2 format.\n\n"
                                                       "Standard Fix: Open your file in Excel and use 'Save As' to Save it as 'Excel Workbook (.xlsx)'."
                                                       "\n\nThis will convert any old or fake formats into a standard one that this app can read.")
                                    messagebox.showerror("Error", f"Failed to import: {error_msg}")
                                return

            if df is None: return

            # Standardize columns to match our structure
            column_map = {col.lower().replace(" ", ""): col for col in df.columns}
            required_fields = ["App Name", "UserName", "Email", "Phone No", "Password"]
            final_map = {}
            
            for field in required_fields:
                key = field.lower().replace(" ", "")
                if key in column_map:
                    final_map[column_map[key]] = field
                else:
                    messagebox.showerror("Error", f"Excel file must contain column: {field}\nFound columns: {', '.join(df.columns)}")
                    return
            
            df = df.rename(columns=final_map)
            
            count = 0
            for _, row in df.iterrows():
                app = str(row["App Name"]) if not pd.isna(row["App Name"]) else ""
                user = str(row["UserName"]) if not pd.isna(row["UserName"]) else ""
                email = str(row["Email"]) if not pd.isna(row["Email"]) else ""
                phone = str(row["Phone No"]) if not pd.isna(row["Phone No"]) else ""
                pwd = str(row["Password"]) if not pd.isna(row["Password"]) else ""
                
                if not app or not pwd: continue 
                
                encrypted_pass = Security.encrypt(pwd, self.key)
                self.db.add_entry(app, user, email, phone, encrypted_pass, self.current_user)
                count += 1
            
            self.refresh_table()
            self.auto_backup()
            messagebox.showinfo("Import", f"Successfully imported {count} entries from the file.")
        except Exception as e:
            error_msg = str(e)
            if "OLE2 compound document" in error_msg:
                error_msg = "The file format is not compatible. Please try saving as .xlsx."
            messagebox.showerror("Error", f"Failed to import: {error_msg}")

    def auto_backup(self):
        if not self.current_user: return
        
        backup_dir = r"D:\Advance Password Manager Backup"
        user_dir = os.path.join(backup_dir, self.current_user)
        
        if not os.path.exists(user_dir):
            try:
                os.makedirs(user_dir, exist_ok=True)
            except Exception:
                return # Silent fail for auto-backup
        
        filename = f"backup_{self.current_user}.json"
        path = os.path.join(user_dir, filename)
        
        try:
            entries = self.db.get_entries(self.current_user)
            data = []
            for row in entries:
                data.append({
                    "app_name": row[1],
                    "username": row[2],
                    "email": row[3],
                    "phone": row[4],
                    "password": row[5]
                })
            with open(path, "w") as f:
                json.dump(data, f, indent=4)
        except Exception:
            pass # Silent fail for background auto-backup


if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordManagerApp(root)
    root.mainloop()
