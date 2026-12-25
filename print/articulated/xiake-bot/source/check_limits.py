"""按 ASSEMBLY.md 里的限位重扫：check_limits.py <组> <膝最大角> <抬腿最大角>"""
import sys,bot as B
K,H=float(sys.argv[2]),float(sys.argv[3])
for j,v in list(B.JD.items()):
    w=list(v)
    if j[1:]=='thigh': w[4]=-H
    if j[1:]=='shin': w[5]=K
    B.JD[j]=type(v)(w)
print(B.JD['Lshin'][4:],B.JD['Lthigh'][4:]); import check as C; C.sweep(sys.argv[1],0,1)
