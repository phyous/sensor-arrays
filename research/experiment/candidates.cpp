// Enumerate feasible layouts in the primary solver order, with optional count limit.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <ctime>
using Bits=__uint128_t;
using Half=uint64_t;
int n,L,limit; long long nodes=0;
bool verify(Bits S){
    for(int d=1;d<L; d++){
        Bits lower=S&(S>>d);
        if(!lower || !(lower&(lower-1)))return false;
        Bits upper=lower<<d;
        // Two or more pairs with a single common sensor must be exactly a two-edge path.
        if((lower&upper) && !((lower&(lower-1))&((lower&(lower-1))-1)))return false;
    }
    return true;
}
Bits full;
bool output(Bits S){
    if(!verify(S))return false;
    
    for(int j=0;j<=L;j++)if((S>>j)&1)printf(" %d",j);
    puts("");static int shown=0;return ++shown>=limit && limit>0;
}
inline void place(int j, Bits &S, Bits &T, Bits &d1, Bits &d2){
    Bits dr=S>>j,dl=T>>(L-j);
    d2|=((dr|dl)&d1)|(dr&dl);
    d1|=dr|dl;
    S|=Bits(1)<<j; T|=Bits(1)<<(L-j);
}
bool walk(int k,int need,Bits S,Bits T,Bits d1,Bits d2){
    nodes++;
    if(need==0)return (d2&full)==full && output(S);
    if(2*k>L||need>L-2*k+1)return false;
    if(need==1){
        // A lag absent now would vanish upon losing the last sensor.
        if((d1&full)!=full)return false;
        Bits possible=((Bits(1)<<(L-k+1))-(Bits(1)<<k));
        Bits missing=full^d2;
        while(missing && possible){
            int d=(uint64_t)missing?__builtin_ctzll((uint64_t)missing):64+__builtin_ctzll((uint64_t)(missing>>64));
            possible&=(S<<d)|(S>>d);
            missing&=missing-1;
        }
        for(;possible;possible&=possible-1)
            if(output(S|(possible&-possible)))return true;
        return false;
    }
    // Distance L-k can only use coordinates in 0..k or L-k..L.
    int hits=((d1>>(L-k))&1)+((d2>>(L-k))&1);
    for(int p=0;p<4;p++){
        int al=p&1,bl=p>>1;
        if(2*k==L && al!=bl)continue;
        if(hits+al+bl<2)continue;
        if(S==T && al<bl)continue;
        int count=al+bl-(2*k==L?al:0);
        if(count>need)continue;
        Bits s=S,t=T,m1=d1,m2=d2;
        if(al)place(k,s,t,m1,m2);
        if(bl && 2*k!=L)place(L-k,s,t,m1,m2);
        if(walk(k+1,need-count,s,t,m1,m2))return true;
    }
    return false;
}
int main(int argc,char** argv){
    if(argc!=5)return 1; limit=atoi(argv[4]);n=atoi(argv[1]); int bottom=atoi(argv[2]);
    for(L=argc>3?atoi(argv[3]):(n*(n-1)/2+1)/2;L>=bottom;--L){
        if(L>120||n<4||L<n-1) return 2;
        nodes=0;clock_t t=clock();
        full=(Bits(1)<<L)-2; Bits e=1|(Bits(1)<<L);bool found=walk(1,n-2,e,e,e-1,0);
        fprintf(stderr,"N=%d L=%d stopped_early=%d nodes=%lld cpu=%.4f\n",n,L,found,nodes,double(clock()-t)/CLOCKS_PER_SEC);fflush(stdout);
        if(found)break;
    }
}
