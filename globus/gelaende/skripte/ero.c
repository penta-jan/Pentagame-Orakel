#include <stdlib.h>
#include <math.h>
#include <string.h>
// Prioritaetsflutung + implizite Flusserosion auf Punktnetz. nb: n*K Nachbarn, dd Abstaende
typedef struct{float h;int i;}P;static P*H;static int hn;
static void push(float h,int i){int c=hn++;while(c){int p=(c-1)/2;if(H[p].h<=h)break;H[c]=H[p];c=p;}H[c].h=h;H[c].i=i;}
static P pop(void){P r=H[0],x=H[--hn];int c=0;for(;;){int k=2*c+1;if(k>=hn)break;if(k+1<hn&&H[k+1].h<H[k].h)k++;if(H[k].h>=x.h)break;H[c]=H[k];c=k;}H[c]=x;return r;}
void fluss(int n,int K,const int*nb,const float*dd,const float*h,const unsigned char*meer,const float*reg,float*f,int*rec,float*dr,int*ord,float*A){
 unsigned char*z=calloc(n,1);H=malloc(sizeof(P)*(n+5));hn=0;int m=0;
 for(int i=0;i<n;i++){f[i]=h[i];rec[i]=i;dr[i]=1;if(meer[i]){z[i]=1;push(h[i],i);}}
 while(hn){P p=pop();int i=p.i;ord[m++]=i;for(int k=0;k<K;k++){int j=nb[(long)i*K+k];if(z[j])continue;z[j]=1;f[j]=h[j]>f[i]+1e-5f?h[j]:f[i]+1e-5f;rec[j]=i;push(f[j],j);}}
 for(int i=0;i<n;i++)if(!meer[i]){float b=0;for(int k=0;k<K;k++){int j=nb[(long)i*K+k];float s=(f[i]-f[j])/dd[(long)i*K+k];if(s>b){b=s;rec[i]=j;dr[i]=dd[(long)i*K+k];}}}
 for(int i=0;i<n;i++)A[i]=reg[i];
 for(int q=m-1;q>=0;q--){int i=ord[q];if(!meer[i]&&rec[i]!=i)A[rec[i]]+=A[i];}
 free(z);free(H);}
void ero(int n,int K,const int*nb,const float*dd,float*h,const unsigned char*meer,const float*reg,const float*U,int T,float k,float dif,float dx){
 float*f=malloc(4L*n),*dr=malloc(4L*n),*A=malloc(4L*n),*g=malloc(4L*n);int*rec=malloc(4L*n),*o=malloc(4L*n);
 for(int t=0;t<T;t++){fluss(n,K,nb,dd,h,meer,reg,f,rec,dr,o,A);
  for(int q=0;q<n;q++){int i=o[q];if(meer[i])continue;int r=rec[i];float c=k*sqrtf(A[i])*dx/dr[i];float hh=h[i]+U[i];if(hh>h[r])hh=(hh+c*h[r])/(1+c);h[i]=hh;}
  for(int i=0;i<n;i++){float s=0;for(int j=0;j<K;j++)s+=h[nb[(long)i*K+j]];g[i]=meer[i]?h[i]:h[i]+dif*(s/K-h[i]);}memcpy(h,g,4L*n);}
 free(f);free(dr);free(A);free(g);free(rec);free(o);}
// Dijkstra mit Knotenkosten, Schluss bei ziel
int weg(int n,int K,const int*nb,const float*dd,const float*c,int a,int b,int*out,int mx){
 float*d=malloc(4L*n);int*v=malloc(4L*n);for(int i=0;i<n;i++)d[i]=1e30f;H=malloc(sizeof(P)*((long)n*K/2+9));hn=0;d[a]=0;v[a]=-1;push(0,a);int ok=0;
 while(hn){P p=pop();if(p.h>d[p.i])continue;if(p.i==b){ok=1;break;}for(int k=0;k<K;k++){int j=nb[(long)p.i*K+k];float e=p.h+dd[(long)p.i*K+k]*.5f*(c[p.i]+c[j]);if(e<d[j]){d[j]=e;v[j]=p.i;push(e,j);}}}
 int m=0;if(ok)for(int i=b;i>=0&&m<mx;i=v[i])out[m++]=i;free(d);free(v);free(H);return m;}
static inline double tri(const double*a,const double*b,const double*p){return (a[1]*b[2]-a[2]*b[1])*p[0]+(a[2]*b[0]-a[0]*b[2])*p[1]+(a[0]*b[1]-a[1]*b[0])*p[2];}
int kreuz(const double*a,int n,const double*b,int m){int c=0;for(int i=0;i<n-1;i++){const double*p=a+3*i,*q=p+3;double s=tri(p,q,b);for(int j=0;j<m-1;j++){const double*r=b+3*j,*t=r+3;double u=tri(p,q,t);if(s*u<0&&p[0]*r[0]+p[1]*r[1]+p[2]*r[2]>.9&&tri(r,t,p)*tri(r,t,q)<0)c++;s=u;}}return c;}
