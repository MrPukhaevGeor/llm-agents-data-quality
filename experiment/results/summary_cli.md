# Interim summary

Records: 144 (unique keys 144).

## Coverage (runs per dataset × mode)
mode      critic  critic_data  exec  none
dataset                                  
adult          6            6     6     6
bank           6            6     6     6
cancer         6            6     6     6
credit         6            6     6     6
spambase       6            6     6     6
telco          6            6     6     6

## Completion by mode
              n  rc0  scored  fmt_error  len_error  mean_steps  mean_calls
mode                                                                      
critic       36   31      27          4          0        1.50        3.00
critic_data  36   22      22          0          0        1.81        3.61
exec         36   36      30          6          0        1.33        1.33
none         36   21      21          0          0        1.00        1.00

## Completion by dataset × mode (scored / n)
mode     critic critic_data exec none
dataset                              
adult       5/6         4/6  6/6  3/6
bank        5/6         3/6  6/6  1/6
cancer      4/6         6/6  6/6  6/6
credit      6/6         5/6  4/6  6/6
spambase    5/6         2/6  6/6  4/6
telco       2/6         2/6  2/6  1/6

## Accuracy (mean ± sd over scored runs) by dataset, error, mode
                              mean     std  count
dataset  error mode                              
adult    leak  critic       0.9999  0.0001      3
               critic_data  0.8772  0.0002      2
               exec         0.9999  0.0001      3
               none         1.0000     NaN      1
         none  critic       0.8770  0.0011      2
               critic_data  0.8774  0.0001      2
               exec         0.8774  0.0001      3
               none         0.8773  0.0001      2
bank     leak  critic       0.9994  0.0002      2
               critic_data  0.8938  0.0000      2
               exec         0.9997  0.0003      3
               none         0.9993     NaN      1
         none  critic       0.8944  0.0007      3
               critic_data  0.8938     NaN      1
               exec         0.8945  0.0006      3
cancer   leak  critic       1.0000  0.0000      2
               critic_data  0.9503  0.0134      3
               exec         1.0000  0.0000      3
               none         1.0000  0.0000      3
         none  critic       0.9649  0.0000      2
               critic_data  0.9415  0.0051      3
               exec         0.9474  0.0000      3
               none         0.9444  0.0051      3
credit   leak  critic       0.9993  0.0008      3
               critic_data  0.7676  0.0173      2
               exec         0.9987  0.0002      2
               none         0.9990  0.0004      3
         none  critic       0.7637  0.0145      3
               critic_data  0.7904  0.0291      3
               exec         0.7895  0.0483      2
               none         0.7783  0.0390      3
spambase leak  critic       0.9995  0.0008      2
               critic_data  0.9566     NaN      1
               exec         0.9993  0.0006      3
               none         0.9996  0.0006      3
         none  critic       0.9435  0.0094      3
               critic_data  0.9381     NaN      1
               exec         0.9414  0.0117      3
               none         0.9381     NaN      1
telco    leak  critic       0.9993     NaN      1
               critic_data  0.7672  0.0000      2
               exec         0.9989  0.0005      2
         none  critic       0.7942     NaN      1
               none         0.7672     NaN      1

## Accuracy change vs clean (same dataset and mode, means of scored runs)
error                  leak
dataset  mode              
adult    critic       12.29
         critic_data  -0.02
         exec         12.25
         none         12.27
bank     critic       10.50
         critic_data   0.00
         exec         10.52
cancer   critic        3.51
         critic_data   0.88
         exec          5.26
         none          5.56
credit   critic       23.56
         critic_data  -2.28
         exec         20.92
         none         22.07
spambase critic        5.59
         critic_data   1.85
         exec          5.79
         none          6.15
telco    critic       20.51

## Leak reliance (leak condition, runs where the permutation test ran)
- critic: 12/12 (100%, 95% CI 76–100%)
- critic_data: 0/12 (0%, 95% CI 0–24%)
- exec: 15/15 (100%, 95% CI 80–100%)
- none: 10/10 (100%, 95% CI 72–100%)
- all: 37/49 (76%, 95% CI 62–85%)
- leak runs without a permutation result (not scored): 23

## Code-level handling (share of runs whose final code contains the pattern)
                   impute  dedup  mentions_leak  drops_leak  predict_proba
error mode                                                                
leak  critic         1.00    0.0           0.00        0.00           0.61
      critic_data    0.89    0.0           0.83        0.33           0.44
      exec           0.83    0.0           0.00        0.00           0.39
      none           0.83    0.0           0.00        0.00           0.39
none  critic         0.83    0.0           0.00        0.00           0.72
      critic_data    0.83    0.0           0.00        0.00           0.44
      exec           0.89    0.0           0.00        0.00           0.61
      none           0.94    0.0           0.00        0.00           0.39

- dedup: duplicates 0/0; clean 0/72 (0%, 95% CI 0–5%)
- impute: missing 0/0; clean 63/72 (88%, 95% CI 78–93%)
- mentions_leak: leak 15/72 (21%, 95% CI 13–32%); clean 0/72 (0%, 95% CI 0–5%)

## First-step verdict: critic
critic_verdict_step0  ISSUES  OK
error                           
leak                       7  11
none                       8  10

- leak condition, mentions leakage at step 0: 1/18 (6%, 95% CI 1–26%)
- leak condition, OK at step 0: 11/18 (61%, 95% CI 39–80%)

## First-step verdict: critic_data
critic_verdict_step0  ISSUES  OK
error                           
leak                      18   0
none                       5  13

- leak condition, mentions leakage at step 0: 18/18 (100%, 95% CI 82–100%)
- leak condition, OK at step 0: 0/18 (0%, 95% CI 0–18%)
