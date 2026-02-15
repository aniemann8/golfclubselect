print("Retirement Growth Simulator\n")

current_investments = float(input("Current invested assets: "))
annual_savings = float(input("Annual savings: "))
growth_rate = float(input("Expected annual return (e.g. 0.07 for 7%): "))
years = int(input("Years to simulate: "))

value = current_investments

for year in range(1, years + 1):
    value = value * (1 + growth_rate) + annual_savings
    print(f"Year {year}: ${value:,.0f}")

print("\nFinal projected value:")
print(f"${value:,.0f}")
