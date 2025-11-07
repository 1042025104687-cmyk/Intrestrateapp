import configparser
import tkinter as tk
from configparser import ConfigParser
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
            

class intrestrateapp:
    def __init__(self):       
        self.root = tk.Tk()
        self.root.title("Interest Rate App")
        
        # Initialize config
        self.config = intrestconfig()
        self.create_widget()
        
        self.root.mainloop()
    
    def create_widget(self):
        # Add labels for the entry fields
        tk.Label(self.root, text="Enter Loan Amount:", font=('calibre', 10)).pack(pady=5)
        self.pripamt = tk.Entry(self.root, font=('calibre',10, 'bold'), width=40)
        self.pripamt.pack(pady=5)
        
        tk.Label(self.root, text="Enter Years:", font=('calibre', 10)).pack(pady=5)
        self.years = tk.Entry(self.root, font=('calibre',10, 'bold'),  width=40)
        self.years.pack(pady=5)

        def submit_handler():
            import tkinter.messagebox as messagebox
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
            messagebox.showinfo("Loan Result", 
                              f"Loan Details:\n"
                              f"Principal Amount: €{principal:.2f}\n"
                              f"Interest Rate: {rate*100:.1f}%\n"
                              f"Duration: {int(years)} years\n"
                              f"Final Amount: €{final_amount:.2f}")
        
        self.submitbutton = tk.Button(self.root, text='Calculate', command=submit_handler)
        self.submitbutton.pack(pady=10)



if __name__ == "__main__":
    app = intrestrateapp()
    config = intrestconfig()
