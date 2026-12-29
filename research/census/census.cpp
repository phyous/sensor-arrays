// Count every array in both orientations. Compile with -O3 -std=c++17.
// Position 0 and L are occupied. A bit in seen means "occurs", not "robust".
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cassert>
#include <algorithm>
using u64 = uint64_t;
using Mask = __uint128_t;
constexpr Mask bit(int i){return Mask(1)<<i;}
inline int low(Mask x){
    return u64(x)? __builtin_ctzll(u64(x)):64+__builtin_ctzll(u64(x>>64));
}
inline int high(Mask x){
    return u64(x>>64)?127-__builtin_clzll(u64(x>>64)):63-__builtin_clzll(u64(x));
}
int n,L;
Mask required;
long long solutions, nodes, finalists, full;
void screen(Mask s){
    ++finalists;
    // Count actual pairs. Then test each interior failure by deletion.
    for(int d=1;d<L;++d){
        Mask a=s&(s>>d);
        if(!(a&(a-1)))return;
    }
    ++full;
    Mask interior=s&~(1|bit(L));
    for(Mask v=interior;v;v&=v-1){
        Mask rem=s^(v&-v), have=0;
        for(Mask u=rem;u;u&=u-1) have|=rem>>low(u);
        if((have&required)!=required)return;
    }
    ++solutions;
    std::printf("S");
    for(Mask v=s;v;v&=v-1)std::printf(" %d",low(v));
    std::puts("");
}
void fill(int k, int remaining, Mask s, Mask reversed, Mask seen){
    ++nodes;
    if(remaining>L-2*k+1)return;
    if(remaining<=2){
        Mask missing=required&~seen;
        if(remaining==0){if(!missing)screen(s); return;}
        if(remaining==1 && missing)return;
        Mask c=bit(L-k+1)-bit(k);
        // With two free positions each must separately supply every
        // currently absent distance even if the other position is lost.
        while(missing){
            int d=high(missing);
            c&=(s<<d)|(s>>d);
            if(!c || (remaining==2 && !(c&(c-1))))return;
            missing^=bit(d);
        }
        while(c){
            Mask f=c&-c; c^=f;
            if(remaining==1)screen(s|f);
            else for(Mask g=c;g;g&=g-1)screen(s|f|(g&-g));
        }
        return;
    }
    // The two candidate sites are distinct because at least three are open.
    int j=L-k;
    Mask existing=s&(s>>j);
    Mask x=bit(k),y=bit(j);
    Mask left=(s>>k)|(reversed>>j),right=(s>>j)|(reversed>>k);
    if(existing){
        if(existing&(existing-1))fill(k+1,remaining,s,reversed,seen);
        fill(k+1,remaining-1,s|x,reversed|y,seen|left);
        fill(k+1,remaining-1,s|y,reversed|x,seen|right);
    }
    fill(k+1,remaining-2,s|x|y,reversed|y|x,seen|left|right|bit(j-k));
}
int main(int argc,char **argv){
    if(argc!=3)return 1;
    n=std::atoi(argv[1]); L=std::atoi(argv[2]);
    if(n<4 || n>24 || L<n-1 || L>120)return 2;
    required=bit(L)-2;
    fill(1,n-2,1|bit(L),1|bit(L),0);
    std::printf("N=%d L=%d calls=%lld finalists=%lld double=%lld robust=%lld\n",n,L,nodes,finalists,full,solutions);
}
