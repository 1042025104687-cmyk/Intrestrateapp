def intrestrates(princpleamt,intrest,years):
    finalamount = princpleamt * ((1+intrest) ** years)
    return int(finalamount)

print("Welcome to deele college")
pripamt = int(input("Enter Loan amount: "))
intrest = 0.035
years = int(input("Enter Years to take loan for :"))

usecase1 = intrestrates(pripamt,intrest,years)
print(usecase1)
