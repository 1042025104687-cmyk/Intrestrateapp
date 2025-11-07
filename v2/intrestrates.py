#pripamt = int(input("Enter Loan amount: "))
#intrest = 0.035
#years = int(input("Enter Years to take loan for :"))



import tkinter as tk

class intrestrateapp:
    def __init__(self):       
        self.root = tk.Tk()
        self.root.title("Intrest Rate app")
        
        self.inputvars = []
        self.create_widget()
        self.submit()
        
        self.root.mainloop()
    
    def create_widget(self):
        self.pripamt = tk.Entry(self.root,text = "Loan Requested Amount", font=('calibre',10, 'bold'), width=40)
        self.pripamt.pack(pady=10)
        
        self.years = tk.Entry(self.root,text = "How many years are you requesting for the loan ?", font=('calibre',10, 'bold'),  width=40)
        self.years.pack(pady=10)
        
        self.submitbutton = tk.Button(self.root, text='Submit', command=self.submit)
        self.submitbutton.pack(pady=10)
        
    def submit(self):
        prpamt = 1000
        yearamt = 5
        print(prpamt,0.035,yearamt)
        


if __name__ == "__main__":
    app = intrestrateapp()
    app.root.mainloop()
