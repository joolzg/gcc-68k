/* long double: prints operands and results of random calculations, floatchk.py checks them exactly */
int printf(const char*,...);
typedef union { long double x; unsigned w[3]; } X; typedef union { double d; unsigned w[2]; } D; typedef union { float f; unsigned w; } F;
static unsigned s=12345; static unsigned rn(void){ s^=s<<13; s^=s>>17; s^=s<<5; return s; }
static X mk(int near){ X r; unsigned k=rn()%16; int e;
 r.w[1]=rn()|0x80000000u; r.w[2]=rn();
 switch(rn()%8){case 0:r.w[2]=0;break;case 1:r.w[1]=0x80000000u;r.w[2]=0;break;case 2:r.w[1]=r.w[2]=~0u;break;case 3:r.w[2]&=0xfffff800;break;case 4:r.w[1]&=0xffff0000;r.w[2]=rn()&1;break; case 5:r.w[2]=0x400|(r.w[2]&0xfffff800);break;}
 e=0x3fff+(int)(rn()%70)-35; if(k==0)e=rn()&0x7fff; if(k==1)e=rn()%70; if(k==2)e=0x7ffe - rn()%40; if(k==3)e=0x3fff-1022-(int)(rn()%60)+4; if(k==4)e=0x3fff+1023-(int)(rn()%4)+1; if(k==5)e=0x3fff-126-(int)(rn()%30)+3; if(k==6)e=0x3fff+127-(int)(rn()%4)+1;
 if(k==7){unsigned q=rn()%6; if(q==0){e=0;r.w[1]=r.w[2]=0;} if(q==1){e=0x7fff;r.w[1]=r.w[2]=0;} if(q==2){e=0x7fff;} if(q==3){e=0;r.w[1]&=0x7fffffff>>(rn()%31);} }
 r.w[0]=(e<<16)|(rn()&0x80000000u); return r; }
__attribute__((noipa)) long double ad(long double a,long double b){return a+b;}
__attribute__((noipa)) long double su(long double a,long double b){return a-b;}
__attribute__((noipa)) long double mu(long double a,long double b){return a*b;}
__attribute__((noipa)) long double di(long double a,long double b){return a/b;}
__attribute__((noipa)) long double ne(long double a){return -a;}
__attribute__((noipa)) int cm(long double a,long double b){return (a<b)|(a<=b)<<1|(a==b)<<2|(a!=b)<<3|(a>=b)<<4|(a>b)<<5|__builtin_isunordered(a,b)<<6;}
__attribute__((noipa)) double td(long double a){return a;}
__attribute__((noipa)) float ts(long double a){return a;}
__attribute__((noipa)) long double xd(double a){return a;}
__attribute__((noipa)) long double xs(float a){return a;}
__attribute__((noipa)) long double xi(int a){return a;} __attribute__((noipa)) long double xu(unsigned a){return a;}
__attribute__((noipa)) long double xll(long long a){return a;} __attribute__((noipa)) long double xull(unsigned long long a){return a;}
__attribute__((noipa)) int ix(long double a){return a;} __attribute__((noipa)) unsigned ux(long double a){return a;}
__attribute__((noipa)) long long llx(long double a){return a;} __attribute__((noipa)) unsigned long long ullx(long double a){return a;}
static void px(X x){printf(" %08x%08x%08x",x.w[0],x.w[1],x.w[2]);}
int main(void){ int i; for(i=0;i<COUNT;i++){ X a=mk(0),b=mk(0),r; D d,d2; F f,f2;
 if(rn()%4==0){b=a; b.w[0]^=rn()&0x80010000u; b.w[2]^=rn()&1; if(b.w[0]>>16&0x7fff)b.w[1]|=0x80000000u; if((b.w[0]>>16&0x7fff)==0x7fff&&a.w[1]>>31)b=a;}
 printf("A");px(a);px(b); r.x=ad(a.x,b.x);px(r); r.x=su(a.x,b.x);px(r); r.x=mu(a.x,b.x);px(r); r.x=di(a.x,b.x);px(r); r.x=ne(a.x);px(r);
 d.d=td(a.x); f.f=ts(a.x); printf(" %x %08x%08x %08x",cm(a.x,b.x),d.w[0],d.w[1],f.w);
 d2.w[0]=rn(); d2.w[1]=rn(); if(rn()%4==0)d2.w[0]&=0x800fffff; f2.w=rn(); if(rn()%4==0)f2.w&=0x807fffff;
 printf(" %08x%08x",d2.w[0],d2.w[1]); r.x=xd(d2.d);px(r); printf(" %08x",f2.w); r.x=xs(f2.f);px(r);
 { unsigned u=rn()>>(rn()&31); long long l=((long long)(int)rn()<<32|rn())>>(rn()&63); printf(" %08x",u); r.x=xi(u);px(r); r.x=xu(u);px(r); printf(" %08x%08x",(unsigned)(l>>32),(unsigned)l); r.x=xll(l);px(r); r.x=xull(l);px(r);
 b=mk(0); b.w[0]=(0x3fff+(int)(rn()%68)-2)<<16|(rn()&0x80000000u); if(!(b.w[1]>>31))b.w[1]|=0x80000000u; px(b); l=llx(b.x); printf(" %08x %08x %08x%08x",ix(b.x),ux(b.x),(unsigned)(l>>32),(unsigned)l); l=ullx(b.x); printf(" %08x%08x",(unsigned)(l>>32),(unsigned)l); }
 printf("\n"); } return 0; }
