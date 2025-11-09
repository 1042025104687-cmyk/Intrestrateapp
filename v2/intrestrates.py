import configparser
import tkinter as tk
from configparser import ConfigParser
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import json
import os
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np
class LoanManager:
    def __init__(self):
        self.loans_file = 'loans_data.json'
        self.loans = self.load_loans()
        
    def load_loans(self):
        if os.path.exists(self.loans_file):
            try:
                with open(self.loans_file, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_loans(self):
        with open(self.loans_file, 'w') as f:
            json.dump(self.loans, f, indent=2)
    
    def add_loan(self, principal, rate, years, monthly_payment=None):
        loan_id = len(self.loans) + 1
        loan = {
            'id': loan_id,
            'principal': principal,
            'rate': rate,
            'years': years,
            'start_date': datetime.now().strftime('%Y-%m-%d'),
            'monthly_payment': monthly_payment,
            'remaining_balance': principal
        }
        self.loans.append(loan)
        self.save_loans()
        return loan_id
    
    def get_loan_by_id(self, loan_id):
        for loan in self.loans:
            if loan['id'] == loan_id:
                return loan
        return None
    
    def calculate_monthly_payment(self, principal, rate, years):
        monthly_rate = rate / 12
        num_payments = years * 12
        if monthly_rate == 0:
            return principal / num_payments
        return principal * (monthly_rate * (1 + monthly_rate)**num_payments) / ((1 + monthly_rate)**num_payments - 1)
    
    def calculate_payoff_time(self, loan_id, monthly_payment):
        loan = self.get_loan_by_id(loan_id)
        if not loan:
            return None
            
        balance = loan['remaining_balance']
        rate = loan['rate']
        monthly_rate = rate / 12
        
        if monthly_payment <= balance * monthly_rate:
            return "Payment too low - loan will never be paid off"
        
        months = 0
        while balance > 0.01:  # Stop when balance is essentially zero
            interest_payment = balance * monthly_rate
            principal_payment = monthly_payment - interest_payment
            balance -= principal_payment
            months += 1
            
            if months > 1200:  # Safety check for 100 years
                return "More than 100 years"
        
        return months
    
    def update_loan_payment(self, loan_id, payment_amount):
        loan = self.get_loan_by_id(loan_id)
        if not loan:
            return False
            
        monthly_rate = loan['rate'] / 12
        interest_payment = loan['remaining_balance'] * monthly_rate
        principal_payment = payment_amount - interest_payment
        
        if principal_payment > 0:
            loan['remaining_balance'] -= principal_payment
            if loan['remaining_balance'] < 0:
                loan['remaining_balance'] = 0
            self.save_loans()
            return True
        return False
    
    def generate_amortization_schedule(self, loan_id, monthly_payment=None):
        loan = self.get_loan_by_id(loan_id)
        if not loan:
            return None
            
        if monthly_payment is None:
            monthly_payment = loan.get('monthly_payment', self.calculate_monthly_payment(loan['principal'], loan['rate'], loan['years']))
        
        balance = loan['principal']
        monthly_rate = loan['rate'] / 12
        
        schedule = []
        month = 0
        
        while balance > 0.01 and month < 1200:  # Safety limit
            month += 1
            interest_payment = balance * monthly_rate
            principal_payment = min(monthly_payment - interest_payment, balance)
            balance -= principal_payment
            
            schedule.append({
                'month': month,
                'payment': monthly_payment,
                'principal': principal_payment,
                'interest': interest_payment,
                'balance': balance
            })
            
            if balance <= 0:
                break
        
        return schedule
    
    def get_loans_summary(self):
        total_principal = sum(loan['principal'] for loan in self.loans)
        total_remaining = sum(loan['remaining_balance'] for loan in self.loans)
        total_paid = total_principal - total_remaining
        
        return {
            'total_loans': len(self.loans),
            'total_principal': total_principal,
            'total_remaining': total_remaining,
            'total_paid': total_paid
        }

class ThemeManager:
    def __init__(self, root, config):
        self.root = root
        self.config = config
        self.themes = {
            'default': {
                'name': 'Default Light',
                'background': '#f0f0f0',
                'foreground': '#000000',
                'accent': '#0078d4',
                'button_bg': '#e1e1e1',
                'button_fg': '#000000',
                'entry_bg': '#ffffff',
                'entry_fg': '#000000',
                'select_bg': '#0078d4',
                'select_fg': '#ffffff'
            },
            'dark': {
                'name': 'Dark Theme',
                'background': '#2b2b2b',
                'foreground': '#ffffff',
                'accent': '#4fc3f7',
                'button_bg': '#404040',
                'button_fg': '#ffffff',
                'entry_bg': '#3c3c3c',
                'entry_fg': '#ffffff',
                'select_bg': '#4fc3f7',
                'select_fg': '#ffffff'
            },
            'blue': {
                'name': 'Blue Theme',
                'background': '#e3f2fd',
                'foreground': '#0d47a1',
                'accent': '#1976d2',
                'button_bg': '#bbdefb',
                'button_fg': '#0d47a1',
                'entry_bg': '#ffffff',
                'entry_fg': '#0d47a1',
                'select_bg': '#1976d2',
                'select_fg': '#ffffff'
            },
            'green': {
                'name': 'Green Theme',
                'background': '#e8f5e8',
                'foreground': '#1b5e20',
                'accent': '#4caf50',
                'button_bg': '#c8e6c9',
                'button_fg': '#1b5e20',
                'entry_bg': '#ffffff',
                'entry_fg': '#1b5e20',
                'select_bg': '#4caf50',
                'select_fg': '#ffffff'
            },
            'purple': {
                'name': 'Purple Theme',
                'background': '#f3e5f5',
                'foreground': '#4a148c',
                'accent': '#9c27b0',
                'button_bg': '#e1bee7',
                'button_fg': '#4a148c',
                'entry_bg': '#ffffff',
                'entry_fg': '#4a148c',
                'select_bg': '#9c27b0',
                'select_fg': '#ffffff'
            }
        }
        self.current_theme = self.config.get_theme()
        
    def apply_theme(self, theme_name):
        if theme_name not in self.themes:
            theme_name = 'default'
            
        theme = self.themes[theme_name]
        self.current_theme = theme_name
        
        # Save theme to config
        self.config.set_theme_setting('Theme', theme_name)
        self.config.set_theme_setting('Background', theme['background'])
        self.config.set_theme_setting('Foreground', theme['foreground'])
        self.config.set_theme_setting('AccentColor', theme['accent'])
        
        # Apply to root window
        self.root.configure(bg=theme['background'])
        
        # Configure ttk styles
        style = ttk.Style()
        
        # Configure notebook style
        style.configure('TNotebook', background=theme['background'])
        style.configure('TNotebook.Tab', background=theme['button_bg'], foreground=theme['button_fg'])
        style.map('TNotebook.Tab', background=[('selected', theme['accent']), ('active', theme['button_bg'])])
        
        # Configure frame styles
        style.configure('TFrame', background=theme['background'])
        style.configure('TLabel', background=theme['background'], foreground=theme['foreground'])
        
        # Configure button styles
        style.configure('TButton', 
                       background=theme['button_bg'], 
                       foreground=theme['button_fg'],
                       relief='flat',
                       borderwidth=1)
        style.map('TButton', 
                 background=[('active', theme['accent']), ('pressed', theme['accent'])],
                 foreground=[('active', theme['select_fg']), ('pressed', theme['select_fg'])],
                 relief=[('pressed', 'sunken'), ('active', 'raised')])
        
        # Configure entry styles
        style.configure('TEntry', 
                       fieldbackground=theme['entry_bg'], 
                       foreground=theme['entry_fg'],
                       borderwidth=1)
        
        # Configure treeview styles
        style.configure('Treeview', background=theme['entry_bg'], foreground=theme['entry_fg'])
        style.configure('Treeview.Heading', background=theme['button_bg'], foreground=theme['button_fg'])
        style.map('Treeview', background=[('selected', theme['select_bg'])],
                 foreground=[('selected', theme['select_fg'])])
        
        # Update existing tkinter widgets
        self.update_tkinter_widgets(theme)
        
        return theme
    
    def update_tkinter_widgets(self, theme):
        """Update existing tkinter widgets with new theme colors"""
        def update_widget(widget):
            try:
                widget_class = widget.winfo_class()
                
                if widget_class == 'Button':
                    widget.configure(
                        bg=theme['button_bg'],
                        fg=theme['button_fg'],
                        activebackground=theme['accent'],
                        activeforeground=theme['select_fg'],
                        relief='flat',
                        borderwidth=1
                    )
                elif widget_class == 'Label':
                    widget.configure(
                        bg=theme['background'],
                        fg=theme['foreground']
                    )
                elif widget_class == 'Entry':
                    widget.configure(
                        bg=theme['entry_bg'],
                        fg=theme['entry_fg'],
                        insertbackground=theme['foreground'],
                        selectbackground=theme['select_bg'],
                        selectforeground=theme['select_fg']
                    )
                elif widget_class == 'Frame':
                    widget.configure(bg=theme['background'])
                elif widget_class == 'Toplevel':
                    widget.configure(bg=theme['background'])
                
                # Recursively update child widgets
                for child in widget.winfo_children():
                    update_widget(child)
                    
            except tk.TclError:
                # Skip widgets that can't be configured
                pass
        
        # Start from root and update all widgets
        update_widget(self.root)
    
    def get_available_themes(self):
        return [(key, theme['name']) for key, theme in self.themes.items()]

class intrestconfig:
    def __init__(self):
        self.config = ConfigParser()
        self.config_file = 'intrestconfig.ini'
        
        # Try to read existing config file
        if self.read_config():
            print("Loaded existing config file")
        else:
            # Create default config if file doesn't exist
            self.config['DEFAULT'] = {
                'InterestRate': '0.035'
            }
            self.config['THEME'] = {
                'Theme': 'default',
                'Background': '#f0f0f0',
                'Foreground': '#000000',
                'AccentColor': '#0078d4',
                'FontFamily': 'Segoe UI',
                'FontSize': '10'
            }
            self.write_config()
            print("Created new config file with default settings")
    
    def read_config(self):
        try:
            return self.config.read(self.config_file)
        except:
            return False
            
    def write_config(self):
        with open(self.config_file, 'w') as configfile:
            self.config.write(configfile)
    
    def get_interest_rate(self):
        return float(self.config.get('DEFAULT', 'InterestRate', fallback='0.035'))
    
    def get_theme(self):
        return self.config.get('THEME', 'Theme', fallback='default')
    
    def get_background_color(self):
        return self.config.get('THEME', 'Background', fallback='#f0f0f0')
    
    def get_foreground_color(self):
        return self.config.get('THEME', 'Foreground', fallback='#000000')
    
    def get_accent_color(self):
        return self.config.get('THEME', 'AccentColor', fallback='#0078d4')
    
    def get_font_family(self):
        return self.config.get('THEME', 'FontFamily', fallback='Segoe UI')
    
    def get_font_size(self):
        return int(self.config.get('THEME', 'FontSize', fallback='10'))
    
    def set_theme_setting(self, key, value):
        if 'THEME' not in self.config:
            self.config['THEME'] = {}
        self.config['THEME'][key] = value
        self.write_config()
    
    def set_interest_rate(self, rate):
        if 'DEFAULT' not in self.config:
            self.config['DEFAULT'] = {}
        self.config['DEFAULT']['InterestRate'] = str(rate)
        self.write_config()
            

class intrestrateapp:
    def __init__(self):       
        self.root = tk.Tk()
        self.root.title("Interest Rate & Loan Management App")
        self.root.geometry("900x600")
        
        # Initialize config and loan manager
        self.config = intrestconfig()
        self.loan_manager = LoanManager()
        self.theme_manager = ThemeManager(self.root, self.config)
        
        # Apply saved theme
        self.theme_manager.apply_theme(self.config.get_theme())
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs
        self.create_loan_calculator_tab()
        self.create_loan_manager_tab()
        self.create_settings_tab()
        
        self.root.mainloop()
    
    def create_loan_calculator_tab(self):
        # Loan Calculator Tab
        calc_frame = ttk.Frame(self.notebook)
        self.notebook.add(calc_frame, text="Loan Calculator")
        
        # Add labels for the entry fields
        ttk.Label(calc_frame, text="Enter Loan Amount:", font=('calibre', 10)).pack(pady=5)
        self.pripamt = ttk.Entry(calc_frame, font=('calibre',10, 'bold'), width=40)
        self.pripamt.pack(pady=5)
        
        ttk.Label(calc_frame, text="Enter Years:", font=('calibre', 10)).pack(pady=5)
        self.years = ttk.Entry(calc_frame, font=('calibre',10, 'bold'),  width=40)
        self.years.pack(pady=5)

        def submit_handler():
            try:
                principal = float(self.pripamt.get())
                years = float(self.years.get())
                if principal <= 0 or years <= 0:
                    messagebox.showerror("Error", "Please enter positive values for loan amount and years")
                    return
            except ValueError:
                messagebox.showerror("Error", "Please enter valid numbers")
                return
                
            rate = self.config.get_interest_rate()
            final_amount = principal * ((1 + rate) ** years)
            monthly_payment = self.loan_manager.calculate_monthly_payment(principal, rate, years)
            
            # Ask if user wants to save this as a loan
            result = messagebox.askyesno("Save Loan", 
                                       f"Loan Details:\n"
                                       f"Principal Amount: €{principal:.2f}\n"
                                       f"Interest Rate: {rate*100:.1f}%\n"
                                       f"Duration: {int(years)} years\n"
                                       f"Monthly Payment: €{monthly_payment:.2f}\n"
                                       f"Final Amount: €{final_amount:.2f}\n\n"
                                       f"Would you like to save this loan for management?")
            
            if result:
                loan_id = self.loan_manager.add_loan(principal, rate, years, monthly_payment)
                messagebox.showinfo("Loan Saved", f"Loan saved with ID: {loan_id}")
                self.refresh_loan_list()
        
        self.submitbutton = ttk.Button(calc_frame, text='Calculate Loan', command=submit_handler)
        self.submitbutton.pack(pady=10)
    
    def create_loan_manager_tab(self):
        # Loan Manager Tab
        manager_frame = ttk.Frame(self.notebook)
        self.notebook.add(manager_frame, text="Manage Loans")
        
        # Create a paned window to split between loan list and graphs
        paned_window = ttk.PanedWindow(manager_frame, orient=tk.HORIZONTAL)
        paned_window.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Left side - Loan list and controls
        left_frame = ttk.Frame(paned_window)
        paned_window.add(left_frame, weight=1)
        
        # Loan list
        ttk.Label(left_frame, text="Your Existing Loans:", font=('calibre', 12, 'bold')).pack(pady=5)
        
        # Create treeview for loan list
        columns = ('ID', 'Principal', 'Rate %', 'Years', 'Monthly Payment', 'Remaining')
        self.loan_tree = ttk.Treeview(left_frame, columns=columns, show='headings', height=8)
        
        for col in columns:
            self.loan_tree.heading(col, text=col)
            self.loan_tree.column(col, width=90)
        
        self.loan_tree.pack(pady=10, padx=10, fill='both', expand=True)
        
        # Buttons frame
        buttons_frame = ttk.Frame(left_frame)
        buttons_frame.pack(pady=10)
        
        ttk.Button(buttons_frame, text="Refresh", command=self.refresh_loan_list).pack(side='left', padx=2)
        ttk.Button(buttons_frame, text="Payoff Time", command=self.calculate_payoff_dialog).pack(side='left', padx=2)
        ttk.Button(buttons_frame, text="Make Payment", command=self.make_payment_dialog).pack(side='left', padx=2)
        ttk.Button(buttons_frame, text="Show Amortization", command=self.show_amortization_graph).pack(side='left', padx=2)
        
        # Right side - Graphs
        right_frame = ttk.Frame(paned_window)
        paned_window.add(right_frame, weight=1)
        
        # Graph notebook for multiple graph types
        self.graph_notebook = ttk.Notebook(right_frame)
        self.graph_notebook.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Create graph frames
        self.create_summary_graph()
        self.create_balance_graph()
        
        # Initialize loan list
        self.refresh_loan_list()
    
    def refresh_loan_list(self):
        # Clear existing items
        for item in self.loan_tree.get_children():
            self.loan_tree.delete(item)
        
        # Add loans to tree
        for loan in self.loan_manager.loans:
            values = (
                loan['id'],
                f"€{loan['principal']:.2f}",
                f"{loan['rate']*100:.1f}%",
                loan['years'],
                f"€{loan.get('monthly_payment', 0):.2f}",
                f"€{loan['remaining_balance']:.2f}"
            )
            self.loan_tree.insert('', 'end', values=values)
        
        # Update graphs
        self.update_summary_graph()
        self.update_balance_graph()
    
    def calculate_payoff_dialog(self):
        selected = self.loan_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a loan first")
            return
        
        # Get loan ID from selection
        loan_id = int(self.loan_tree.item(selected[0])['values'][0])
        
        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Calculate Payoff Time")
        dialog.geometry("400x200")
        self.apply_theme_to_dialog(dialog)
        
        ttk.Label(dialog, text="Enter Monthly Payment Amount:", font=('calibre', 10)).pack(pady=10)
        payment_entry = ttk.Entry(dialog, font=('calibre', 10, 'bold'), width=20)
        payment_entry.pack(pady=5)
        
        result_label = ttk.Label(dialog, text="", font=('calibre', 10), wraplength=350)
        result_label.pack(pady=10)
        
        def calculate():
            try:
                payment = float(payment_entry.get())
                if payment <= 0:
                    messagebox.showerror("Error", "Please enter a positive payment amount")
                    return
                
                months = self.loan_manager.calculate_payoff_time(loan_id, payment)
                
                if isinstance(months, str):
                    result_label.config(text=months)
                else:
                    years = months // 12
                    remaining_months = months % 12
                    result_text = f"Time to pay off: {years} years and {remaining_months} months\n({months} total months)"
                    result_label.config(text=result_text)
                    
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid payment amount")
        
        ttk.Button(dialog, text="Calculate", command=calculate).pack(pady=5)
    
    def make_payment_dialog(self):
        selected = self.loan_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a loan first")
            return
        
        # Get loan ID from selection
        loan_id = int(self.loan_tree.item(selected[0])['values'][0])
        loan = self.loan_manager.get_loan_by_id(loan_id)
        
        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Make Payment")
        dialog.geometry("400x250")
        self.apply_theme_to_dialog(dialog)
        
        ttk.Label(dialog, text=f"Loan ID: {loan_id}", font=('calibre', 10, 'bold')).pack(pady=5)
        ttk.Label(dialog, text=f"Current Balance: €{loan['remaining_balance']:.2f}", font=('calibre', 10)).pack(pady=5)
        ttk.Label(dialog, text=f"Suggested Monthly Payment: €{loan.get('monthly_payment', 0):.2f}", font=('calibre', 10)).pack(pady=5)
        
        ttk.Label(dialog, text="Enter Payment Amount:", font=('calibre', 10)).pack(pady=10)
        payment_entry = ttk.Entry(dialog, font=('calibre', 10, 'bold'), width=20)
        payment_entry.pack(pady=5)
        
        def make_payment():
            try:
                payment = float(payment_entry.get())
                if payment <= 0:
                    messagebox.showerror("Error", "Please enter a positive payment amount")
                    return
                
                if self.loan_manager.update_loan_payment(loan_id, payment):
                    messagebox.showinfo("Payment Made", f"Payment of €{payment:.2f} processed successfully!")
                    self.refresh_loan_list()
                    dialog.destroy()
                else:
                    messagebox.showerror("Error", "Payment amount is too low to cover interest")
                    
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid payment amount")
        
        ttk.Button(dialog, text="Make Payment", command=make_payment).pack(pady=10)
    
    def create_summary_graph(self):
        # Summary Graph Tab
        summary_frame = ttk.Frame(self.graph_notebook)
        self.graph_notebook.add(summary_frame, text="Loan Summary")
        
        # Create matplotlib figure
        self.summary_fig = Figure(figsize=(6, 4), dpi=100)
        self.summary_canvas = FigureCanvasTkAgg(self.summary_fig, summary_frame)
        self.summary_canvas.get_tk_widget().pack(fill='both', expand=True)
        
        self.update_summary_graph()
    
    def create_balance_graph(self):
        # Balance Comparison Graph Tab
        balance_frame = ttk.Frame(self.graph_notebook)
        self.graph_notebook.add(balance_frame, text="Loan Balances")
        
        # Create matplotlib figure
        self.balance_fig = Figure(figsize=(6, 4), dpi=100)
        self.balance_canvas = FigureCanvasTkAgg(self.balance_fig, balance_frame)
        self.balance_canvas.get_tk_widget().pack(fill='both', expand=True)
        
        self.update_balance_graph()
    
    def update_summary_graph(self):
        self.summary_fig.clear()
        
        if not self.loan_manager.loans:
            ax = self.summary_fig.add_subplot(111)
            ax.text(0.5, 0.5, 'No loans to display', ha='center', va='center', transform=ax.transAxes)
            self.summary_canvas.draw()
            return
        
        summary = self.loan_manager.get_loans_summary()
        
        # Create pie chart for loan overview
        ax1 = self.summary_fig.add_subplot(121)
        labels = ['Paid Off', 'Remaining']
        sizes = [summary['total_paid'], summary['total_remaining']]
        colors = ['lightgreen', 'lightcoral']
        
        if summary['total_paid'] > 0 or summary['total_remaining'] > 0:
            ax1.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
            ax1.set_title('Total Loan Progress')
        
        # Create bar chart for individual loans
        ax2 = self.summary_fig.add_subplot(122)
        loan_ids = [str(loan['id']) for loan in self.loan_manager.loans]
        remaining_balances = [loan['remaining_balance'] for loan in self.loan_manager.loans]
        
        bars = ax2.bar(loan_ids, remaining_balances, color='skyblue')
        ax2.set_title('Remaining Balances by Loan')
        ax2.set_xlabel('Loan ID')
        ax2.set_ylabel('Balance (€)')
        
        # Add value labels on bars
        for bar, balance in zip(bars, remaining_balances):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + max(remaining_balances)*0.01,
                    f'€{balance:.0f}', ha='center', va='bottom', fontsize=8)
        
        self.summary_fig.tight_layout()
        self.summary_canvas.draw()
    
    def update_balance_graph(self):
        self.balance_fig.clear()
        
        if not self.loan_manager.loans:
            ax = self.balance_fig.add_subplot(111)
            ax.text(0.5, 0.5, 'No loans to display', ha='center', va='center', transform=ax.transAxes)
            self.balance_canvas.draw()
            return
        
        ax = self.balance_fig.add_subplot(111)
        
        # Create comparison of original vs remaining amounts
        loan_ids = [f"Loan {loan['id']}" for loan in self.loan_manager.loans]
        original_amounts = [loan['principal'] for loan in self.loan_manager.loans]
        remaining_amounts = [loan['remaining_balance'] for loan in self.loan_manager.loans]
        
        x = np.arange(len(loan_ids))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, original_amounts, width, label='Original Amount', color='lightblue')
        bars2 = ax.bar(x + width/2, remaining_amounts, width, label='Remaining Balance', color='orange')
        
        ax.set_xlabel('Loans')
        ax.set_ylabel('Amount (€)')
        ax.set_title('Original vs Remaining Loan Amounts')
        ax.set_xticks(x)
        ax.set_xticklabels(loan_ids)
        ax.legend()
        
        # Add value labels on bars
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + max(original_amounts)*0.01,
                       f'€{height:.0f}', ha='center', va='bottom', fontsize=8)
        
        self.balance_fig.tight_layout()
        self.balance_canvas.draw()
    
    def show_amortization_graph(self):
        selected = self.loan_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a loan first")
            return
        
        # Get loan ID from selection
        loan_id = int(self.loan_tree.item(selected[0])['values'][0])
        
        # Create new window for amortization schedule
        amort_window = tk.Toplevel(self.root)
        amort_window.title(f"Amortization Schedule - Loan {loan_id}")
        amort_window.geometry("800x600")
        self.apply_theme_to_dialog(amort_window)
        
        # Create matplotlib figure
        fig = Figure(figsize=(10, 8), dpi=100)
        canvas = FigureCanvasTkAgg(fig, amort_window)
        canvas.get_tk_widget().pack(fill='both', expand=True)
        
        # Generate amortization schedule
        schedule = self.loan_manager.generate_amortization_schedule(loan_id)
        
        if not schedule:
            fig.text(0.5, 0.5, 'Unable to generate schedule', ha='center', va='center')
            canvas.draw()
            return
        
        months = [payment['month'] for payment in schedule]
        balances = [payment['balance'] for payment in schedule]
        principal_payments = [payment['principal'] for payment in schedule]
        interest_payments = [payment['interest'] for payment in schedule]
        
        # Create subplots
        ax1 = fig.add_subplot(221)  # Balance over time
        ax1.plot(months, balances, 'b-', linewidth=2)
        ax1.set_title('Remaining Balance Over Time')
        ax1.set_xlabel('Month')
        ax1.set_ylabel('Balance (€)')
        ax1.grid(True, alpha=0.3)
        
        ax2 = fig.add_subplot(222)  # Principal vs Interest
        ax2.plot(months, principal_payments, 'g-', label='Principal', linewidth=2)
        ax2.plot(months, interest_payments, 'r-', label='Interest', linewidth=2)
        ax2.set_title('Principal vs Interest Payments')
        ax2.set_xlabel('Month')
        ax2.set_ylabel('Payment Amount (€)')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        ax3 = fig.add_subplot(223)  # Cumulative payments
        cumulative_principal = np.cumsum(principal_payments)
        cumulative_interest = np.cumsum(interest_payments)
        ax3.plot(months, cumulative_principal, 'g-', label='Cumulative Principal', linewidth=2)
        ax3.plot(months, cumulative_interest, 'r-', label='Cumulative Interest', linewidth=2)
        ax3.set_title('Cumulative Payments')
        ax3.set_xlabel('Month')
        ax3.set_ylabel('Amount (€)')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        ax4 = fig.add_subplot(224)  # Payment breakdown pie chart (total)
        total_principal = sum(principal_payments)
        total_interest = sum(interest_payments)
        ax4.pie([total_principal, total_interest], 
                labels=['Total Principal', 'Total Interest'],
                colors=['lightgreen', 'lightcoral'],
                autopct='%1.1f%%',
                startangle=90)
        ax4.set_title('Total Payment Breakdown')
        
        fig.tight_layout()
        canvas.draw()
    
    def create_settings_tab(self):
        # Settings Tab
        settings_frame = ttk.Frame(self.notebook)
        self.notebook.add(settings_frame, text="Settings")
        
        # Main container with padding
        main_container = ttk.Frame(settings_frame)
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Theme Settings Section
        theme_section = ttk.LabelFrame(main_container, text="Theme Settings", padding=15)
        theme_section.pack(fill='x', pady=(0, 15))
        
        # Current theme display
        current_theme_frame = ttk.Frame(theme_section)
        current_theme_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(current_theme_frame, text="Current Theme:", font=('Segoe UI', 10, 'bold')).pack(side='left')
        current_theme = next((theme['name'] for key, theme in self.theme_manager.themes.items() 
                             if key == self.theme_manager.current_theme), 'Default Light')
        self.current_theme_label = ttk.Label(current_theme_frame, text=current_theme, 
                                           font=('Segoe UI', 10))
        self.current_theme_label.pack(side='left', padx=(10, 0))
        
        # Theme selection
        theme_selection_frame = ttk.Frame(theme_section)
        theme_selection_frame.pack(fill='x', pady=(0, 15))
        
        ttk.Label(theme_selection_frame, text="Select Theme:", font=('Segoe UI', 10)).pack(anchor='w', pady=(0, 5))
        
        # Create theme buttons in a grid
        themes_grid = ttk.Frame(theme_selection_frame)
        themes_grid.pack(fill='x')
        
        self.create_theme_buttons(themes_grid)
        
        # Application Settings Section
        app_section = ttk.LabelFrame(main_container, text="Application Settings", padding=15)
        app_section.pack(fill='x', pady=(0, 15))
        
        # Interest rate setting
        rate_frame = ttk.Frame(app_section)
        rate_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(rate_frame, text="Default Interest Rate:", font=('Segoe UI', 10)).pack(side='left')
        self.rate_var = tk.StringVar(value=str(self.config.get_interest_rate() * 100))
        rate_entry = ttk.Entry(rate_frame, textvariable=self.rate_var, width=10)
        rate_entry.pack(side='left', padx=(10, 5))
        ttk.Label(rate_frame, text="%").pack(side='left')
        
        def save_rate():
            try:
                rate = float(self.rate_var.get()) / 100
                if 0 <= rate <= 1:
                    self.config.set_interest_rate(rate)
                    messagebox.showinfo("Settings Saved", "Interest rate updated successfully!")
                else:
                    messagebox.showerror("Invalid Rate", "Interest rate must be between 0% and 100%")
            except ValueError:
                messagebox.showerror("Invalid Rate", "Please enter a valid number")
        
        ttk.Button(rate_frame, text="Save Rate", command=save_rate).pack(side='left', padx=(10, 0))
        
        # Font settings
        font_frame = ttk.Frame(app_section)
        font_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(font_frame, text="Font Family:", font=('Segoe UI', 10)).pack(side='left')
        self.font_var = tk.StringVar(value=self.config.get_font_family())
        font_combo = ttk.Combobox(font_frame, textvariable=self.font_var, width=15)
        font_combo['values'] = ('Segoe UI', 'Arial', 'Calibri', 'Times New Roman', 'Courier New')
        font_combo.pack(side='left', padx=(10, 20))
        
        ttk.Label(font_frame, text="Font Size:", font=('Segoe UI', 10)).pack(side='left')
        self.font_size_var = tk.StringVar(value=str(self.config.get_font_size()))
        size_combo = ttk.Combobox(font_frame, textvariable=self.font_size_var, width=8)
        size_combo['values'] = ('8', '9', '10', '11', '12', '14', '16')
        size_combo.pack(side='left', padx=(10, 20))
        
        def save_font():
            self.config.set_theme_setting('FontFamily', self.font_var.get())
            self.config.set_theme_setting('FontSize', self.font_size_var.get())
            messagebox.showinfo("Settings Saved", "Font settings updated! Please restart the application to see changes.")
        
        ttk.Button(font_frame, text="Save Font", command=save_font).pack(side='left', padx=(10, 0))
        
        # Actions Section
        actions_section = ttk.LabelFrame(main_container, text="Actions", padding=15)
        actions_section.pack(fill='x')
        
        actions_frame = ttk.Frame(actions_section)
        actions_frame.pack()
        
        def reset_settings():
            result = messagebox.askyesno("Reset Settings", 
                                       "Are you sure you want to reset all settings to default values?")
            if result:
                # Reset to default theme
                self.theme_manager.apply_theme('default')
                self.config.set_interest_rate(0.035)
                self.config.set_theme_setting('FontFamily', 'Segoe UI')
                self.config.set_theme_setting('FontSize', '10')
                self.rate_var.set('3.5')
                self.font_var.set('Segoe UI')
                self.font_size_var.set('10')
                self.update_current_theme_label()
                messagebox.showinfo("Settings Reset", "All settings have been reset to default values!")
        
        def export_settings():
            try:
                settings_data = {
                    'theme': self.config.get_theme(),
                    'interest_rate': self.config.get_interest_rate(),
                    'font_family': self.config.get_font_family(),
                    'font_size': self.config.get_font_size()
                }
                with open('settings_export.json', 'w') as f:
                    json.dump(settings_data, f, indent=2)
                messagebox.showinfo("Export Successful", "Settings exported to 'settings_export.json'")
            except Exception as e:
                messagebox.showerror("Export Failed", f"Failed to export settings: {str(e)}")
        
        ttk.Button(actions_frame, text="Reset to Defaults", command=reset_settings).pack(side='left', padx=(0, 10))
        ttk.Button(actions_frame, text="Export Settings", command=export_settings).pack(side='left', padx=(0, 10))
    
    def create_theme_buttons(self, parent):
        row = 0
        col = 0
        for theme_key, theme_name in self.theme_manager.get_available_themes():
            def apply_theme_cmd(key=theme_key, name=theme_name):
                self.theme_manager.apply_theme(key)
                self.update_current_theme_label()
                messagebox.showinfo("Theme Applied", f"Applied {name} theme!")
            
            # Create a frame for each theme button with preview color
            theme_frame = ttk.Frame(parent)
            theme_frame.grid(row=row, column=col, padx=5, pady=5, sticky='ew')
            
            # Theme preview color
            theme_colors = self.theme_manager.themes[theme_key]
            preview_frame = tk.Frame(theme_frame, bg=theme_colors['accent'], width=20, height=20)
            preview_frame.pack(side='left', padx=(0, 5))
            preview_frame.pack_propagate(False)
            
            # Theme button
            theme_btn = ttk.Button(theme_frame, text=theme_name, command=apply_theme_cmd)
            theme_btn.pack(side='left', fill='x', expand=True)
            
            col += 1
            if col >= 2:  # Two themes per row
                col = 0
                row += 1
        
        # Configure grid weights for proper resizing
        for i in range(2):
            parent.columnconfigure(i, weight=1)
    
    def update_current_theme_label(self):
        current_theme = next((theme['name'] for key, theme in self.theme_manager.themes.items() 
                             if key == self.theme_manager.current_theme), 'Default Light')
        self.current_theme_label.config(text=current_theme)
    
    def apply_theme_to_dialog(self, dialog):
        """Apply current theme to a dialog window"""
        current_theme_key = self.theme_manager.current_theme
        theme = self.theme_manager.themes[current_theme_key]
        
        # Apply theme to the dialog window
        dialog.configure(bg=theme['background'])
        
        # Apply theme to all widgets in the dialog after a short delay
        # This ensures widgets are created before styling
        def style_dialog():
            self.theme_manager.update_tkinter_widgets(theme)
        
        dialog.after(10, style_dialog)



if __name__ == "__main__":
    app = intrestrateapp()
    config = intrestconfig()
