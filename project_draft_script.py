# -*- coding: utf-8 -*-
"""
Created on Mon Nov  2 10:11:54 2026

@author: wrllo
"""
import os
import pandas as pd
from linreg1 import linreg1

# Number of data sets
ncase = 10

# Data directory and file base names
data_dir_base = 'data_set_'
data_file_base = 'Specimen_RawData_'

# Column numbers (MATLAB is 1-indexed, Python is 0-indexed)
colstrain = 3  # MATLAB column 4 -> Python index 3
colstress = 4  # MATLAB column 5 -> Python index 4

# number of header lines in data file before data appears
nheader=7

# Initialize repetitions per case
nrep = [0] * ncase

failure_strain_data = [[],[],[],[],[],[],[],[],[],[]]
uts_data = [[],[],[],[],[],[],[],[],[],[]]
e_data =  [[],[],[],[],[],[],[],[],[],[]]

# Loop over data sets
figcount = 0
"Looping through data_set 1-10"
for ic in range(1, ncase + 1):
    # Construct directory name
    dirname = f"{data_dir_base}{ic}"
    "ic is number of data_set"
    
    print(f"ic = {ic} dirname = {dirname}")

    # List CSV files in directory
    if not os.path.isdir(dirname):
#        print(f"Directory {dirname} does not exist.")
        continue

    file_list = [f for f in os.listdir(dirname) if f.endswith('.csv')]
    nrep[ic - 1] = len(file_list)
#    print(f"ic = {ic} dirname = {dirname} nrep = {nrep[ic - 1]}")

    # New figure for each dataset
    #figcount += 1
    #plt.figure(figcount)

    # Loop over repetitions
    "Looping through sample sets in data_set 1-30 ish"
    for ir in range(1, nrep[ic - 1] + 1):
        #print(f"dataset = {ir}")
        # Construct full file path
        filename = f"{data_file_base}{ir}.csv"
        filepath = os.path.join(dirname, filename)
 #       print(f"ic = {ic} dirname = {dirname} nrep = {nrep[ic - 1]} ir = {ir} file = {filename}")

        if not os.path.isfile(filepath):
            print(f"File {filepath} not found.")
            continue

        # Read CSV file
        # the skiprows option causes it to skip the header lines
        # the thousands option tells it to ignore commas in the csv file
        tempdata = pd.read_csv(filepath, skiprows=nheader, thousands=',')
        nrow = tempdata.shape[0]

  #     print(f"case {ic}, rep {ir}, file {filepath} has {nrow} rows of data.")

        # Extract strain and stress
        strain = tempdata.iloc[:, colstrain]
        stress = tempdata.iloc[:, colstress]

        "If statements to filter bad datasets"
        if stress[0] < 0:
            print(f"Subset {ir} starts negative")
            continue
        
        if len(strain) < 100:
            print(f"Subset {ir} has < 100 data points")
            continue
        
        
        "Threshold value = .20 could tweak depending on if it cuts early or too late"
        threshold = .20
        failure_index = None
        "Looping in datapoints inside of sample set"
        for i in range(50,len(stress)):
                
            scaled_drop = abs((stress[i] - stress[i-1]) / stress[i-1])
            
            if scaled_drop > threshold:
                failure_stress = stress[i-1] 
                failure_index = i - 1   #Index of failure strain 
                #print(f"failure index = {failure_index}")
                break

            
        if failure_index is None:
            print(f"No failure found for subset {ir}")
            continue
        failure_strain = strain[failure_index]
            
            
        "Updating list with datapoint"
        failure_strain_data[ic-1].append(failure_strain)
            
        clipped_df = tempdata[0:failure_index]

        stress = clipped_df.iloc[:,colstress]
        strain = clipped_df.iloc[:,colstrain]

        
        # Find the strain at UTS
        index_uts = stress.idxmax()
        strain_uts = strain.loc[index_uts]
        uts = stress.loc[index_uts]
        uts_data[ic-1].append(uts)
        
        "Finding Elastic Modulus"
        elastic_start = 75
        elastic_end = failure_index - 50
        
        
        (b0, b1), (b0_sd, b1_sd), MOF = linreg1(
            strain[elastic_start:elastic_end], 
            stress[elastic_start:elastic_end])

        modulusav = b1
        modulussd = b1_sd
        
        e_data[ic-1].append(modulusav)
        
print(len(failure_strain_data[0]))
print(failure_strain_data[0][0])
print(len(uts_data[0]))
print(uts_data[0][0])
print(len(e_data[0]))
print(e_data[0][0])


failure_export = {"Dataset_1": failure_strain_data[0], 
                  "Dataset_2": failure_strain_data[1], 
                  "Dataset_3": failure_strain_data[2], 
                  "Dataset_4": failure_strain_data[3], 
                  "Dataset_5": failure_strain_data[4], 
                  "Dataset_6": failure_strain_data[5], 
                  "Dataset_7": failure_strain_data[6], 
                  "Dataset_8": failure_strain_data[7], 
                  "Dataset_9": failure_strain_data[8], 
                  "Dataset_10": failure_strain_data[9]}

failure_frame = pd.DataFrame(dict([(k, pd.Series(v)) for k, v in failure_export.items()]))
# Export to CSV without the row index numbers
#failure_frame.to_csv("failure_strain_data.csv", index=False)

uts_export = {"Dataset_1": uts_data[0], 
                  "Dataset_2": uts_data[1], 
                  "Dataset_3": uts_data[2], 
                  "Dataset_4": uts_data[3], 
                  "Dataset_5": uts_data[4], 
                  "Dataset_6": uts_data[5], 
                  "Dataset_7": uts_data[6], 
                  "Dataset_8": uts_data[7], 
                  "Dataset_9": uts_data[8], 
                  "Dataset_10": uts_data[9]}

uts_frame = pd.DataFrame(dict([(k, pd.Series(v)) for k, v in uts_export.items()]))

# Export to CSV without the row index numbers
#uts_frame.to_csv("uts_data.csv", index=False)


e_export = {"Dataset_1": e_data[0], 
                  "Dataset_2": e_data[1], 
                  "Dataset_3": e_data[2], 
                  "Dataset_4": e_data[3], 
                  "Dataset_5": e_data[4], 
                  "Dataset_6": e_data[5], 
                  "Dataset_7": e_data[6], 
                  "Dataset_8": e_data[7], 
                  "Dataset_9": e_data[8], 
                  "Dataset_10": e_data[9]}

e_frame = pd.DataFrame(dict([(k, pd.Series(v)) for k, v in e_export.items()]))

# Export to CSV without the row index numbers
e_frame.to_csv("e_data.csv", index=False)
