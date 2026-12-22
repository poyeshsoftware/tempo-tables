// SPDX-License-Identifier: MIT
// a1 = 0. Index order: white pawn, white king, black king, turn (white=0).
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>

constexpr int size = 48*64*64*2;
constexpr uint8_t invalid = 255;
std::array<uint8_t,size> table{};
std::array<std::vector<int>,64> neighbors;
int id(int p,int w,int b,int t){return (((p-8)*64+w)*64+b)*2+t;}
int dist(int a,int b){return std::max(std::abs(a%8-b%8),std::abs(a/8-b/8));}
bool check(int p,int b){return b/8==p/8+1 && std::abs(p%8-b%8)==1;}
bool legal(int p,int w,int b,int t){
    return w!=p && b!=p && dist(w,b)>1 && (t || !check(p,b));
}
// Rook or queen plus king wins unless captured immediately or stalemated.
bool promotion(int q,int w,int b){
    if(dist(q,b)==1 && dist(w,q)>1) return false;
    for(bool queen:{true,false}){
        auto attacked = [=](int s){
            int x=s%8-q%8,y=s/8-q/8;
            if(x && y && !(queen && std::abs(x)==std::abs(y))) return false;
            int step=(x>0)-(x<0)+8*((y>0)-(y<0));
            for(int i=q+step;i!=s;i+=step) if(i==w) return false;
            return true;
        };
        if(attacked(b)) return true;
        for(int s:neighbors[b]) if(s!=q && dist(w,s)>1 && !attacked(s)) return true;
    }
    return false;
}
bool won(int p,int w,int b,int t){
    if(!t){
        for(int s:neighbors[w])
            if(legal(p,s,b,1) && table[id(p,s,b,1)]) return true;
        if(p+8==w || p+8==b) return false;
        if(p>=48) return promotion(p+8,w,b);
        if(table[id(p+8,w,b,1)]) return true;
        return p<16 && p+16!=w && p+16!=b && table[id(p+16,w,b,1)];
    }
    bool moves=false;
    for(int s:neighbors[b]){
        if(dist(s,w)<=1 || check(p,s)) continue;
        if(s==p || !table[id(p,w,s,0)]) return false;
        moves=true;
    }
    return moves || check(p,b);
}
int main(){
    for(int a=0;a<64;a++) for(int b=0;b<64;b++)
        if(dist(a,b)==1) neighbors[a].push_back(b);
    for(int i=0;i<size;i++)
        if(!legal(8+i/8192,(i/128)%64,(i/2)%64,i%2)) table[i]=invalid;
    // Least fixed point. Cycles without a forced exit are draws.
    int changes;
    do{
        changes=0;
        for(int i=size-1;i>=0;i--)
            if(!table[i] && won(8+i/8192,(i/128)%64,(i/2)%64,i%2)){
                table[i]=1;
                changes++;
            }
    }while(changes);
    std::cerr<<"won "<<std::count(table.begin(),table.end(),1)
             <<" drawn "<<std::count(table.begin(),table.end(),0)<<"\n";
    std::ofstream out("site/kpk.bin",std::ios::binary);
    out.write(reinterpret_cast<const char*>(table.data()),size);
    return !out.good();
}
