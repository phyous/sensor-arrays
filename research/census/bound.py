"""Integer-only relaxation via the squared array factor at a rational point."""
def possible(n,L):
    a,b=4*L,9
    x,y,D=a*a-b*b,2*a*b,a*a+b*b
    # z=(x+i*y)/D has unit modulus. All shifts cost >=0.
    re,im,d,excess=1,0,1,n*n
    for j in range(1,L+1):
        re,im,d=re*x-im*y,re*y+im*x,d*D
        required=1 if j==L else 2
        excess=excess*D-2*required*(d-re)
    return excess>=0
for n in range(6,22):
    limit=(n*(n-1)//2+1)//2
    print(n,limit,max(L for L in range(n-1,limit+1) if possible(n,L)))
