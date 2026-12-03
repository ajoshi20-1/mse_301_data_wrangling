# -*- coding: utf-8 -*-
"""
Created on Mon Nov  9 11:07:02 2026

@author: aajos
"""


import numpy as np
import pandas as pd
from scipy.stats import t, chi2
import matplotlib.pyplot as plt


e_data = pd.read_csv('e_data.csv')
uts_data = pd.read_csv('uts_data.csv')
failure_strain_data = pd.read_csv('failure_strain_data.csv')

    
dataset = {1:'Dataset_1', 
           2:'Dataset_2',
           3:'Dataset_3',
           4:'Dataset_4',
           5:'Dataset_5',
           6:'Dataset_6',
           7:'Dataset_7',
           8:'Dataset_8',
           9:'Dataset_9',
           10:'Dataset_10'}

e_means = []
uts_means = []
fs_means = []  

for df_name, df in [('Elastic Modulus',e_data), 
                    ('Ultimate Tensile Strength',uts_data), 
                    ('Failure Strain', failure_strain_data)
                    ]:
  
    means = []
    mean_upper = []
    mean_lower = []
    
    variances = []
    var_upper = []
    var_lower = []
    
    for col in range(1,11):

    
        col_data = df.dropna(subset = [dataset[col]])[dataset[col]].to_numpy()
        
        q1_v1 = np.quantile(col_data, 0.25)
        #print(f"quartile1 = {q1_v1}")

        q3_v1 = np.quantile(col_data, 0.75)
        #print(f"quartile3 = {q3_v1}")
        
        #print(f"{col_data}")
        iqr1 = q3_v1 - q1_v1  #interquartile range
        fac = 1.5 
        #print(f"interquartile range 1= {iqr1} ")
        
        
        # lower quartile limit
        ol_lo1 = q1_v1 - fac*iqr1
        #print(f"lower outlier limit = {ol_lo1}")

        # upper outlier limit
        ol_hi1 = q3_v1 + fac*iqr1
        #print(f"upper outlier limit = {ol_hi1}")
        
        ndata1 = len(col_data)
        #print(f"all data = {ndata1}")
        # initialize a vector with 1's for good data
        good1 = np.ones(ndata1)
        # insert 0's for outliers
        for i in range(len(col_data)):
            
            if col_data[i] < ol_lo1 or col_data[i] > ol_hi1:
                good1[i] = 0
        
            ngood1 = sum(good1)
            
           
            """ Mean and variance calculation """
            
            good_values = col_data[good1 == 1]
            mean1 = np.mean(good_values)
            var1 = np.var(good_values, ddof = 1)
            sd = np.sqrt(var1)
            
            ngood1 = sum(good1)
            
            
        """ Confidence interval on the mean """
        fac1 = sd/np.sqrt(ngood1)
        confint1 = 0.95
        alpha1 = 0.5*(1.0 - confint1)
        plo1 = alpha1
        phi1 = 1.0 - alpha1
        dof1 = ngood1 - 1
        tlo1 = t.ppf(plo1, loc=0.0, df=dof1)
        thi1 = t.ppf(phi1, loc=0.0, df=dof1)
        mulo1 = mean1 + tlo1*fac1
        muhi1 = mean1 + thi1*fac1
        
        """ Confidence interval on the variance """
        confint_var1 = 0.95
        alpha_var1 = 0.5*(1.0 - confint_var1)
        plo_var1 = alpha_var1
        phi_var1 = 1.0 - alpha_var1
        dof_var1 = ngood1 - 1
        fac_var1 = dof_var1*var1
        chi2lo1 = chi2.ppf(plo_var1, df=dof_var1)
        chi2hi1 = chi2.ppf(phi_var1, df=dof_var1)
        siglo1 = fac_var1/chi2hi1
        sighi1 = fac_var1/chi2lo1
        
        means.append(mean1)
        mean_upper.append(muhi1)
        mean_lower.append(mulo1)
        
        variances.append(var1)
        var_upper.append(sighi1)
        var_lower.append(siglo1)

    if df_name == 'Elastic Modulus':
        e_means = means.copy()

    elif df_name == 'Ultimate Tensile Strength':
        uts_means = means.copy()

    elif df_name == 'Failure Strain':
        fs_means = means.copy()
    """ Sorting """
    if df_name == 'Elastic Modulus':
        sort_index = np.argsort(means)[::-1]
        
        for i in sort_index:
            print(dataset[i+1],means[i])

    """ Plotting """
    x = np.arange(len(dataset))
    width = 0.4
    
    # Axis labels based on property being plotted
    if "Failure Strain" in df_name:
        mean_label = "Mean Failure Strain"
        var_label = "Variance of Failure Strain"
    elif "Elastic Modulus" in df_name:
        mean_label = "Mean (MPa)"
        var_label = r"Variance (MPa$^2$)"
    elif "Ultimate Tensile Strength" in df_name:
        mean_label = "Mean (MPa)"
        var_label = r"Variance (MPa$^2$)"
    else:
        mean_label = "Mean"
        var_label = "Variance"
    
    plt.rcParams.update({
        'font.size': 14,
        'axes.titlesize': 18,
        'axes.labelsize': 16,
        'xtick.labelsize': 14,
        'ytick.labelsize': 14,
    })
    
    fig, ax1 = plt.subplots(figsize=(10, 6))
    
    # Mean bars (left axis)
    bars1 = ax1.bar(
        x - width/2,
        means,
        width,
        yerr=np.array([
            np.array(means) - np.array(mean_lower),
            np.array(mean_upper) - np.array(means)
        ]),
        capsize=5,
        edgecolor='black',
        color='steelblue',
        label='Mean'
    )
    
    ax1.set_ylabel(mean_label, color='steelblue')
    ax1.tick_params(axis='y', labelcolor='black')
    
    # Variance bars (right axis)
    ax2 = ax1.twinx()
    
    bars2 = ax2.bar(
        x + width/2,
        variances,
        width,
        yerr=np.array([
            np.array(variances) - np.array(var_lower),
            np.array(var_upper) - np.array(variances)
        ]),
        capsize=5,
        edgecolor='black',
        color='indianred',
        alpha=0.8,
        label='Variance'
    )
    
    ax2.set_ylabel(var_label, color='indianred')
    ax2.tick_params(axis='y', labelcolor='black')
    
    # Shared x-axis
    ax1.set_xticks(x)
    ax1.set_xticklabels(list(dataset.values()), rotation=45)
    ax1.set_xlabel('Dataset')
    
    # Combined legend
    handles1, labels1 = ax1.get_legend_handles_labels()
    handles2, labels2 = ax2.get_legend_handles_labels()
    
    ax1.legend(
        handles1 + handles2,
        labels1 + labels2,
        loc='upper center',
        bbox_to_anchor=(0.5, 1.15),
        ncol=2,
        fontsize=14
    )
    
    ax1.set_title(
        f'{df_name} Mean and Variance with 95% Confidence Intervals',
        fontsize=18,
        pad=35
    )
    
    plt.tight_layout()
    
    filename = f"{df_name.replace(' ', '_')}_Combined.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    
    plt.show()

""" Correlation coefficient"""
e_uts = np.corrcoef(e_means, uts_means)[0,1]
e_fs = np.corrcoef(e_means, fs_means)[0,1]
uts_fs = np.corrcoef(uts_means, fs_means)[0,1]

print(e_uts)
print(e_fs)
print(uts_fs)