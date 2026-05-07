#Import packages
import numpy as np
import os

columns = 0

#Initialize an array of arrays; we want to store each array from our output file in here
arrays = []

#Delete the previous .tex file. If none exists, make one
try:
    os.remove("table.tex")
except:
    print("File does not already exist. Creating...")

open("table.tex", 'w').close()

#Strip the array formatting, like brackets and commas, and take the values, preserving their order and grouping
with open('params.txt') as f:
    for line in f:
        line = line.strip()

        if not line:
            continue

        line = line.strip('[]')         
        nums = [float(x) for x in line.split(',')]
        arrays.append(np.array(nums))

#Find the length of the longest array and use it to format the table(s)
for i in arrays:
    if(len(i) > columns):
        columns = len(i)

#Generate string to format table columns for arbitrarily many parameters
initString = "\\documentclass{article} \n\\usepackage{array} \n\\usepackage{rotating} \n\\begin{document} \n"
columnString = "\\begin{sidewaysfigure} \n\\begin{center} \n \\small \n\\begin{tabular}{ |"

for i in range(0, columns):
    columnString = columnString + "m{5em}|"

#Print all of the neccessary latex formatting for a table
with open("table.tex", "a") as f:
    print(f"{initString}", file = f)
    print(f"{columnString}" + "}" + "\n\\hline", file = f)

    for j in arrays:
        for i in range(0, columns):
            try:
                j[i] = round(j[i], 2)
            except:
                pass

            #Python is weird about triple backslashes. We want to print a double backslash, but \ is an escape character, so in order to print one, you need two.
            #So, to print two, you need three, but you can't do that, so we just concatenate two single backslashes together, hence \\ + \\
            if(i == (columns - 1) ):
                try:
                    print(str(j[i]) + "\\" + "\\", file = f)
                    print(f"\\hline", file = f)
                except:
                    print("\\" + "\\", file = f)
                    print(f"\\hline", file = f)
            else:
                try:
                    print(f"{j[i]}&", file = f)
                except:
                    print("& ", file = f)

        for i in range(0, 2):
            print("\n", file = f)

    print(f"\\end{{tabular}} \n\\end{{center}} \n\\end{{sidewaysfigure}}", file = f)

    print(f"\\end{{document}}", file = f)

#Expand to function-based capability: pass in an arbitrary number of arrays and have the program generate a table of the correct size
#Ability to pass in table labels