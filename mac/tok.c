/* Token PKCS#11 finto, solo per prove: chiave e certificato inventati. */
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include "dati.h"
#ifdef _WIN32
#include <windows.h>
#define E __declspec(dllexport)
#pragma pack(push,1)
#else
#define E __attribute__((visibility("default")))
#endif
typedef unsigned long U; typedef unsigned char B;
typedef struct{B a,b;}V;
typedef struct{V v;B man[32];U fl;B lib[32];V lv;}INFO;
typedef struct{B d[64],m[32];U fl;V h,f;}SLOT;
typedef struct{B lab[32],man[32],mod[16],ser[16];U fl,ms,s,mr,r,maxp,minp,tpu,fpu,tpr,fpr;V h,f;B t[16];}TOK;
typedef struct{U slot,st,fl,e;}SES;
typedef struct{U m;void*p;U l;}MEC;
typedef struct{U mi,ma,fl;}MI;
typedef struct{U t;void*p;U l;}AT;
#ifdef _WIN32
#pragma pack(pop)
#endif
static FILE*lg;static void L(const char*s,U a){
#ifdef _WIN32
 if(!lg){char p[MAX_PATH];HMODULE h;GetModuleHandleExA(6,(LPCSTR)&L,&h);GetModuleFileNameA(h,p,MAX_PATH);strcat(p,".log");lg=fopen(p,"a");}
#else
 if(!lg)lg=fopen("/tmp/tok/tok.log","a");
#endif
 if(lg){fprintf(lg,"%s %lu\n",s,a);fflush(lg);}}
static int in;static int dentro;static U segno=0;static U trov[8];static int nt,pt;
static void sp(B*d,const char*s,int n){memset(d,' ',n);memcpy(d,s,strlen(s));}
/* aritmetica: Montgomery a 32 bit, 64 parole */
#define W 64
static uint32_t N_[W],n0;
static int cmp(const uint32_t*a,const uint32_t*b){for(int i=W-1;i>=0;i--)if(a[i]!=b[i])return a[i]>b[i]?1:-1;return 0;}
static void sub(uint32_t*a,const uint32_t*b){uint64_t c=0;for(int i=0;i<W;i++){uint64_t t=(uint64_t)a[i]-b[i]-c;a[i]=(uint32_t)t;c=(t>>32)&1;}}
static void mm(uint32_t*r,const uint32_t*a,const uint32_t*b){uint32_t t[W+2]={0};for(int i=0;i<W;i++){uint64_t c=0;for(int j=0;j<W;j++){uint64_t x=(uint64_t)a[i]*b[j]+t[j]+c;t[j]=(uint32_t)x;c=x>>32;}uint64_t x=(uint64_t)t[W]+c;t[W]=(uint32_t)x;t[W+1]=(uint32_t)(x>>32);uint32_t q=t[0]*n0;c=((uint64_t)q*N_[0]+t[0])>>32;for(int j=1;j<W;j++){uint64_t y=(uint64_t)q*N_[j]+t[j]+c;t[j-1]=(uint32_t)y;c=y>>32;}x=(uint64_t)t[W]+c;t[W-1]=(uint32_t)x;t[W]=t[W+1]+(uint32_t)(x>>32);}
 if(t[W]||cmp(t,N_)>=0)sub(t,N_);memcpy(r,t,W*4);}
static void da(uint32_t*r,const B*b){for(int i=0;i<W;i++){const B*p=b+256-4*(i+1);r[i]=(uint32_t)p[0]<<24|p[1]<<16|p[2]<<8|p[3];}}
static void rsa(const B*m,B*out){da(N_,MOD);uint32_t x=1;for(int i=0;i<5;i++)x*=2-N_[0]*x;n0=-x;
 uint32_t R[W]={0},M[W],A[W];/* R=2^2048 mod n */ for(int i=0;i<W;i++)R[i]=0;sub(R,N_);while(cmp(R,N_)>=0)sub(R,N_);
 uint32_t R2[W];memcpy(R2,R,256);for(int i=0;i<2048;i++){uint32_t c=R2[W-1]>>31;for(int j=W-1;j>0;j--)R2[j]=R2[j]<<1|R2[j-1]>>31;R2[0]<<=1;if(c||cmp(R2,N_)>=0)sub(R2,N_);}
 da(M,m);mm(M,M,R2);memcpy(A,R,256);for(int i=0;i<2048;i++){mm(A,A,A);if(ESP[i/8]>>(7-i%8)&1)mm(A,A,M);}
 uint32_t u[W]={1};mm(A,A,u);for(int i=0;i<W;i++){B*p=out+256-4*(i+1);p[0]=A[i]>>24;p[1]=A[i]>>16;p[2]=A[i]>>8;p[3]=A[i];}}
/* oggetti: 1 cert firma, 2 priv firma, 3 pub firma, 4 cert autenticazione, 5 priv, 6 pub */
static int attr(U h,U t,const void**p,U*l){static U u[8];static B si=1,no=0;int g=(h-1)%3,a=h>3;
#define R_(x,y) {*p=(x);*l=(y);return 1;}
#define U_(i,x) {u[i]=(x);*p=&u[i];*l=sizeof(U);return 1;}
#define B_(x) {*p=(x)?&si:&no;*l=1;return 1;}
 switch(t){case 0:U_(0,g==0?1:g==1?3:2) case 1:B_(1) case 2:B_(g==1) case 0x170:B_(0)
 case 3:if(a)R_("CNS0",4) else R_("DS0",3)
 case 0x102:if(a)R_("CNS0",4) else R_("DS0",3)
 case 0x101:R_(SUBJ,sizeof SUBJ)}
 if(g==0)switch(t){case 0x11:if(a)R_(CA,sizeof CA) else R_(CF,sizeof CF) case 0x80:U_(1,0) case 0x81:R_(ISS,sizeof ISS) case 0x82:if(a)R_(SA,sizeof SA) else R_(SF,sizeof SF) case 0x86:B_(0)}
 else switch(t){case 0x100:U_(2,0) case 0x120:R_(MOD,256) case 0x122:R_(PUB,3) case 0x121:U_(3,2048) case 0x108:B_(g==1) case 0x10a:B_(g==2) case 0x103:case 0x165:case 0x164:B_(g==1) case 0x162:B_(0) case 0x163:B_(1) case 0x202:B_(0)
  case 0x104:case 0x105:case 0x106:case 0x107:case 0x109:case 0x10b:case 0x10c:B_(0)}
 return 0;}
static U no_(void){return 0x54;}
static U f1(void*a){L("Initialize",0);if(in)return 0x191;in=1;return 0;}
static U f2(void*a){in=0;dentro=0;return 0;}
static U f3(INFO*i){memset(i,0,sizeof*i);i->v.a=2;i->v.b=20;sp(i->man,"Prova",32);sp(i->lib,"Token finto",32);i->lv.a=1;return 0;}
static U f5(B pr,U*l,U*n){if(!l){*n=1;return 0;}if(*n<1){*n=1;return 0x150;}l[0]=0;*n=1;return 0;}
static U f6(U s,SLOT*i){if(s)return 3;memset(i,0,sizeof*i);sp(i->d,"Lettore finto",64);sp(i->m,"Prova",32);i->fl=7;return 0;}
static U f7(U s,TOK*t){if(s)return 3;memset(t,0,sizeof*t);sp(t->lab,"TOKEN DI PROVA",32);sp(t->man,"Prova",32);sp(t->mod,"Finto",16);sp(t->ser,"0001",16);t->fl=0x40C|2;t->maxp=8;t->minp=4;t->ms=t->mr=0;t->tpu=t->fpu=t->tpr=t->fpr=(U)-1;t->h.a=t->f.a=1;return 0;}
static U f8(U s,U*l,U*n){if(!l){*n=1;return 0;}if(*n<1){*n=1;return 0x150;}l[0]=1;*n=1;return 0;}
static U f9(U s,U m,MI*i){if(m!=1)return 0x70;i->mi=1024;i->ma=4096;i->fl=1|0x800|0x2000;return 0;}
static U f13(U s,U f,void*a,void*n,U*h){if(s)return 3;static U k=1;*h=k++;L("OpenSession",*h);return 0;}
static U f14(U h){return 0;}static U f15(U h){dentro=0;return 0;}
static U f16(U h,SES*s){s->slot=0;s->st=dentro?1:0;s->fl=4;s->e=0;return 0;}
static U f19(U h,U u,B*p,U n){int ok=n==5&&!memcmp(p,"12345",5);L(ok?"Login giusto":"Login sbagliato",n);if(dentro)return 0x100;if(!ok)return 0xA0;dentro=1;return 0;}
static U f20(U h){L("Logout",0);dentro=0;return 0;}
static U f25(U h,U o,AT*t,U n){U r=0;for(U i=0;i<n;i++){const void*p;U l;if(o<1||o>6||!attr(o,t[i].t,&p,&l)){t[i].l=(U)-1;r=0x12;continue;}if(!t[i].p){t[i].l=l;continue;}if(t[i].l<l){t[i].l=(U)-1;r=0x150;continue;}memcpy(t[i].p,p,l);t[i].l=l;}return r;}
static U f27(U h,AT*t,U n){nt=pt=0;for(U o=1;o<=6;o++){if((o-1)%3==1&&!dentro)continue;int v=1;for(U i=0;i<n&&v;i++){const void*p;U l;if(!attr(o,t[i].t,&p,&l)||l!=t[i].l||memcmp(p,t[i].p,l))v=0;}if(v)trov[nt++]=o;}return 0;}
static U f28(U h,U*o,U m,U*n){*n=0;while(pt<nt&&*n<m)o[(*n)++]=trov[pt++];return 0;}
static U f29(U h){return 0;}
static U f43(U h,MEC*m,U k){if(m->m!=1)return 0x70;if(!dentro)return 0x101;segno=k;return 0;}
static U f44(U h,B*d,U n,B*s,U*l){if(!s){*l=256;return 0;}if(*l<256){*l=256;return 0x150;}L(segno==2?"Sign con certificato di firma":"Sign con certificato di autenticazione",n);B m[256];memset(m,0xff,256);m[0]=0;m[1]=1;m[255-n]=0;memcpy(m+256-n,d,n);rsa(m,s);*l=256;return 0;}
typedef U(*FN)(void);
#ifdef _WIN32
#pragma pack(push,1)
#endif
static struct{V v;FN f[68];}FL;
#ifdef _WIN32
#pragma pack(pop)
#endif
E U C_GetFunctionList(void**p){FL.v.a=2;FL.v.b=20;for(int i=0;i<68;i++)FL.f[i]=(FN)no_;
#define S(i,x) FL.f[i-1]=(FN)x;
 S(1,f1)S(2,f2)S(3,f3)S(4,C_GetFunctionList)S(5,f5)S(6,f6)S(7,f7)S(8,f8)S(9,f9)S(13,f13)S(14,f14)S(15,f15)S(16,f16)S(19,f19)S(20,f20)S(25,f25)S(27,f27)S(28,f28)S(29,f29)S(43,f43)S(44,f44)
 *p=&FL;return 0;}
