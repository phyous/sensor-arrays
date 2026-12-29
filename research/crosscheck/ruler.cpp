#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <ctime>
using Bits=__uint128_t;
using Half=uint64_t;
int n,L; long long nodes=0;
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
bool walk(int k, int need, Half a, Half b, Half rb,Bits S){
    nodes++;
    if(need==0){ if(!verify(S))return false;printf("S =");for(int j=0;j<=L;j++)if((S>>j)&1)printf(" %d",j);puts("");return true;}
    if(2*k>L || need>L-2*k+1)return false;
    int hits=__builtin_popcountll(a&rb); // rb at bit j contains b[k-j]
    for(int p=0;p<4;p++){
        int al=p&1,bl=p>>1;
        if(2*k==L && al!=bl)continue;
        if(hits+al+bl<2)continue;
        if(a==b && al<bl)continue;
        int count=al+bl-(2*k==L?al:0);
        if(count>need)continue;
        Bits pos=S|(Bits(al)<<k)|(Bits(bl)<<(L-k));
        if(walk(k+1,need-count,a|(Half(al)<<k),b|(Half(bl)<<k),(rb|bl)<<1,pos))return true;
    }
    return false;
}
int main(int argc,char** argv){
    n=atoi(argv[1]); int bottom=atoi(argv[2]);
    for(L=(n*(n-1)/2+1)/2;L>=bottom;--L){
        if(L>120||n<4||L<n-1) return 2;
        nodes=0;clock_t t=clock();
        bool found=walk(1,n-2,1,1,2,1|(Bits(1)<<L));
        printf("N=%d L=%d found=%d nodes=%lld cpu=%.4f\n",n,L,found,nodes,double(clock()-t)/CLOCKS_PER_SEC);fflush(stdout);
        if(found)break;
    }
}
