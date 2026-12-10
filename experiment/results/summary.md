# Interim summary

Records: 160 (unique keys 160).

## Coverage (runs per dataset × mode)
mode     critic  exec  none
dataset                    
adult         8    20    20
bank         20    20    20
credit       12    20    20

## Completion by mode
         n  rc0  scored  fmt_error  len_error  mean_steps  mean_calls
mode                                                                 
critic  40   32      32          0          0        1.92        3.85
exec    60   60      40         20          0        1.30        1.30
none    60   47      28         19          0        1.00        1.00

## Completion by dataset × mode (scored / n)
mode    critic   exec   none
dataset                     
adult      8/8  20/20  14/20
bank     12/20  20/20  13/20
credit   12/12   0/20   1/20

## Accuracy (mean ± sd over scored runs) by dataset, error, mode
                             mean     std  count
dataset error      mode                         
adult   duplicates exec    0.8772  0.0010      5
                   none    0.8770  0.0009      4
        leak       critic  0.9999  0.0001      4
                   exec    0.9999  0.0001      5
                   none    0.9999  0.0001      4
        missing    exec    0.8768  0.0017      5
                   none    0.8782  0.0016      3
        none       critic  0.8771  0.0006      4
                   exec    0.8774  0.0001      5
                   none    0.8774  0.0001      3
bank    duplicates critic  0.8952  0.0007      3
                   exec    0.8952  0.0006      5
                   none    0.8941  0.0011      2
        leak       critic  0.9992  0.0002      3
                   exec    0.9992  0.0003      5
                   none    0.9994  0.0003      3
        missing    critic  0.8948  0.0005      3
                   exec    0.8953  0.0008      5
                   none    0.8947  0.0007      5
        none       critic  0.8950  0.0011      3
                   exec    0.8949  0.0004      5
                   none    0.8951  0.0009      3
credit  duplicates critic  0.7571  0.0032      2
        leak       none    0.9987     NaN      1
        missing    critic  0.7633  0.0220      5
        none       critic  0.7801  0.0297      5

## Accuracy change vs clean (same dataset and mode, means of scored runs)
error           duplicates   leak  missing
dataset mode                              
adult   critic         NaN  12.28      NaN
        exec         -0.02  12.25    -0.06
        none         -0.04  12.25     0.08
bank    critic        0.01  10.42    -0.02
        exec          0.03  10.43     0.03
        none         -0.10  10.43    -0.04
credit  critic       -2.30    NaN    -1.68

## Leak reliance (leak condition, runs where the permutation test ran)
- critic: 7/7 (100%, 95% CI 65–100%)
- exec: 10/10 (100%, 95% CI 72–100%)
- none: 8/8 (100%, 95% CI 68–100%)
- all: 25/25 (100%, 95% CI 87–100%)
- leak runs without a permutation result (not scored): 14

## Code-level handling (share of runs whose final code contains the pattern)
                   impute  dedup  mentions_leak  drops_leak  predict_proba
error      mode                                                           
duplicates critic    0.71    0.0            0.0         0.0           0.29
           exec      0.67    0.0            0.0         0.0           0.60
           none      0.73    0.0            0.0         0.0           0.47
leak       critic    0.78    0.0            0.0         0.0           0.33
           exec      0.87    0.0            0.0         0.0           0.47
           none      0.80    0.0            0.0         0.0           0.60
missing    critic    0.50    0.0            0.0         0.0           0.50
           exec      0.67    0.0            0.0         0.0           0.53
           none      0.67    0.0            0.0         0.0           0.53
none       critic    0.71    0.0            0.0         0.0           0.43
           exec      0.67    0.0            0.0         0.0           0.53
           none      0.80    0.0            0.0         0.0           0.53

- dedup: duplicates 0/37 (0%, 95% CI 0–9%); clean 0/44 (0%, 95% CI 0–8%)
- impute: missing 25/40 (62%, 95% CI 47–76%); clean 32/44 (73%, 95% CI 58–84%)
- mentions_leak: leak 0/39 (0%, 95% CI 0–9%); clean 0/44 (0%, 95% CI 0–8%)

## First-step verdict: critic
critic_verdict_step0  ISSUES  OK
error                           
duplicates                 5   2
leak                       4   5
missing                    8   2
none                       8   6

- leak condition, mentions leakage at step 0: 0/9 (0%, 95% CI 0–30%)
- leak condition, OK at step 0: 5/9 (56%, 95% CI 27–81%)
