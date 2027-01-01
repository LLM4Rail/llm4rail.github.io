from collections import Counter,defaultdict
A=[tuple(map(int,l.split(';'))) for l in open('../inputs/R3L2.txt') if l[0].isdigit()]
if __name__=='__main__':
 print(len(A),max(max(a,b) for i,a,b,l,u,w in A),sum(l*w for i,a,b,l,u,w in A))
 print(Counter((l,u) for i,a,b,l,u,w in A))
 print(Counter(u-l for i,a,b,l,u,w in A))
 for i,a,b,l,u,w in A:
  if i==1 or (u-l>=10)!=(A[i-2][4]-A[i-2][3]>=10) or (b!=a+1 and u-l<59 and i>4000 and i%100==0):print(i,a,b,l,u,w)
