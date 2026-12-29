// 패드 중심선을 격자에 넣은 2층(L1, L4) 협상형 배선기. 가로·세로로만 가고 자기 패드 안에서는 중심축으로만 움직인다.
// 빌드: clang++ -O3 -march=native -std=c++17 route/nr.cpp -o build/nr     실행: nr <in> <out> <seed> <초> [비아 비용] [꺾임 비용]
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <queue>
#include <algorithm>
#include <random>
#include <chrono>
#include <array>
using namespace std;
struct Sh{int net,ly,kind;double x0,y0,x1,y1,r;};                 // 직사각형/선분 + 반지름. kind 0 패드 1 선 2 비아 3 금지
struct Pd{int net,l;double x,y,hw,hh;int ax;};   // ax: IC 핀의 긴 방향. 1 가로, 2 세로, 0 상관없음
struct Un{int net,cls,plane,grp,vc;double clr,vcost;vector<vector<int>> g;  // g: 묶음마다 패드 번호(음수면 고정 선 위의 점)
 vector<vector<int>> seg;vector<int> via;bool ok=false;};
double HW,HH,CW[16];int K;vector<double> xs,ys;int nx,ny,N;vector<Sh> S;vector<Pd> P;vector<Un> U;vector<vector<vector<pair<double,double>>>> Z;
vector<float> d1[2],d2[2],dh,dpad;vector<int> n1[2],pz[2];vector<unsigned short> occ[16][2],ov[2],oh;vector<float> his[2],hv;vector<float> reg[8][2];
vector<array<int,4>> nb[2];vector<vector<int>> netU;const double VR[2]={.225,.3},HR[2]={.15,.15};double VCm=1,BC=.6;double pf=.4;bool hard=false;
inline double X(int n){return xs[n%nx];} inline double Y(int n){return ys[n/nx];}
double sdist(double x,double y,const Sh&s){double dx,dy;if(s.kind==1){double ax=s.x1-s.x0,ay=s.y1-s.y0,L=ax*ax+ay*ay,k=L>0?((x-s.x0)*ax+(y-s.y0)*ay)/L:0;k=max(0.,min(1.,k));return hypot(x-s.x0-k*ax,y-s.y0-k*ay)-s.r;}dx=max(0.,max(s.x0-x,x-s.x1));dy=max(0.,max(s.y0-y,y-s.y1));double d=hypot(dx,dy);if(d==0&&s.r==0)d=-min(min(x-s.x0,s.x1-x),min(y-s.y0,s.y1-y));return d-s.r;}
template<class F>void box(double a,double b,double c,double d,F f){int x0=lower_bound(xs.begin(),xs.end(),a-1e-9)-xs.begin(),x1=upper_bound(xs.begin(),xs.end(),c+1e-9)-xs.begin(),y0=lower_bound(ys.begin(),ys.end(),b-1e-9)-ys.begin(),y1=upper_bound(ys.begin(),ys.end(),d+1e-9)-ys.begin();for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++)f(y*nx+x);}
vector<int> ep;int epo=0;
void paint(vector<int>&o,int a,int b,double R){double x0=min(X(a),X(b)),x1=max(X(a),X(b)),y0=min(Y(a),Y(b)),y1=max(Y(a),Y(b));box(x0-R,y0-R,x1+R,y1+R,[&](int n){if(ep[n]==epo)return;double dx=max(0.,max(x0-X(n),X(n)-x1)),dy=max(0.,max(y0-Y(n),Y(n)-y1));if(dx*dx+dy*dy<R*R-1e-7){ep[n]=epo;o.push_back(n);}});}
// 자기 패드 근처에서는 패드 폭보다 넓지 않게
int wcls(const Un&u,int l,int n,int ax){int p=pz[l][n];int c=u.cls;if(p>=0&&P[p].net==u.net){double w=ax==0?2*P[p].hh:2*P[p].hw;while(c>0&&CW[c]*2>w+.012)c--;}return c;}
struct Cov{vector<vector<int>> t;vector<int> v[2],h;int bad=0;};
vector<Cov> CO;
void cover(int i){Un&u=U[i];Cov&c=CO[i];c.t.assign(K*2,{});
 for(int k=0;k<K;k++)for(int l=0;l<2;l++){epo++;auto&o=c.t[k*2+l];for(auto&s:u.seg)if(s[0]==l)for(size_t j=2;j<s.size();j++){int ax=s[j]/nx==s[j-1]/nx?0:1;int w=max(wcls(u,l,s[j],ax),wcls(u,l,s[j-1],ax));paint(o,s[j-1],s[j],CW[w]+CW[k]+u.clr);}for(int v:u.via)paint(o,v,v,VR[u.vc]+CW[k]+u.clr);}
 for(int q=0;q<2;q++){epo++;c.v[q].clear();for(auto&s:u.seg)for(size_t j=2;j<s.size();j++){int ax=s[j]/nx==s[j-1]/nx?0:1;paint(c.v[q],s[j-1],s[j],CW[max(wcls(u,s[0],s[j],ax),wcls(u,s[0],s[j-1],ax))]+VR[q]+u.clr);}for(int v:u.via)paint(c.v[q],v,v,VR[u.vc]+VR[q]+u.clr);}
 epo++;c.h.clear();for(int v:u.via)paint(c.h,v,v,.45+HR[u.vc]+.155);}
void addT(int i,int d){auto&c=CO[i];if(c.t.empty())return;for(int k=0;k<K;k++)for(int l=0;l<2;l++)for(int n:c.t[k*2+l])occ[k][l][n]+=d;for(int q=0;q<2;q++)for(int n:c.v[q])ov[q][n]+=d;}
void addH(int i,int d){for(int n:CO[i].h)oh[n]+=d;}
bool inP(double x,double y,const vector<pair<double,double>>&A){bool r=false;for(size_t i=0,j=A.size()-1;i<A.size();j=i++)if((A[i].second>y)!=(A[j].second>y)&&x<(A[j].first-A[i].first)*(y-A[i].second)/(A[j].second-A[i].second)+A[i].first)r=!r;return r;}
double edP(double x,double y,const vector<pair<double,double>>&A){double m=1e9;for(size_t i=0,j=A.size()-1;i<A.size();j=i++){double ax=A[i].first-A[j].first,ay=A[i].second-A[j].second,L=ax*ax+ay*ay,k=L>0?((x-A[j].first)*ax+(y-A[j].second)*ay)/L:0;k=max(0.,min(1.,k));m=min(m,hypot(x-A[j].first-k*ax,y-A[j].second-k*ay));}return m;}
bool inZ(int z,double x,double y,double mg){if(z==0)return true;auto&a=Z[z];if(!inP(x,y,a[0])||edP(x,y,a[0])<mg)return false;for(size_t i=1;i<a.size();i++)if(inP(x,y,a[i])||edP(x,y,a[i])<mg)return false;return true;}
inline float fd(int l,int n,int net){return n1[l][n]==net?d2[l][n]:d1[l][n];}
vector<float> D;vector<int> PR,SE,TG;int tick=0;struct Q{float f;int s;bool operator<(const Q&o)const{return f>o.f;}};
const int DX[4]={1,0,-1,0},DY[4]={0,1,0,-1};
bool viaok(const Un&u,int n){double r=VR[u.vc];for(int l=0;l<2;l++)if(fd(l,n,u.net)<r+u.clr-1e-4)return false;return dpad[n]>=r+.1-1e-4&&dh[n]>=.45+HR[u.vc]-1e-4;}
bool inOwn(const Un&u,int l,int n,int&p){p=pz[l][n];if(p<0||P[p].net!=u.net)return false;return fabs(X(n)-P[p].x)<P[p].hw+.03&&fabs(Y(n)-P[p].y)<P[p].hh+.03;}
// 자기 패드의 가장자리를 타거나, IC 핀을 옆구리로 드나들거나, 패드 바로 앞에서 꺾는 이동에 매기는 벌점
float edgeP(const Un&u,int l,int n,int nn,int ax,double w){float c=0;int seen[8],k=0;double x0=min(X(n),X(nn)),x1=max(X(n),X(nn)),y0=min(Y(n),Y(nn)),y1=max(Y(n),Y(nn));
 for(int q:{n,nn})for(int i:nb[l][q]){if(i<0||P[i].net!=u.net)continue;bool dup=false;for(int j=0;j<k;j++)dup|=seen[j]==i;if(dup||k>7)continue;seen[k++]=i;Pd&p=P[i];if(min(p.hw,p.hh)>.7)continue;
  double dx=max(0.,max(x0-p.x-p.hw,p.x-p.hw-x1)),dy=max(0.,max(y0-p.y-p.hh,p.y-p.hh-y1));if(hypot(dx,dy)>=w+.05-1e-4)continue;
  bool on=ax==0?fabs(y0-p.y)<.031:fabs(x0-p.x)<.031;if(on&&(!p.ax||p.ax-1==ax))continue;c+=p.ax?5:.7;}
 return c;}
bool route(int ui){Un&u=U[ui];u.seg.clear();u.via.clear();int ng=u.g.size();vector<vector<pair<int,int>>> T(ng);
 for(int g=0;g<ng;g++)for(int id:u.g[g]){if(id>=0){Pd&p=P[id];for(int l=0;l<2;l++)if(p.l>>l&1)box(p.x-.031,p.y-.031,p.x+.031,p.y+.031,[&](int n){T[g].push_back({n,l});});}else{int c=-id-1;T[g].push_back({c>>1,c&1});}}
 vector<char> dn(ng,0);vector<pair<int,int>> src=T[0];dn[0]=1;int left=u.plane>=0?1:ng-1;int SV=2*N*4;
 while(left>0){tick++;double a=1e9,b=1e9,c=-1e9,d=-1e9;if(u.plane<0)for(int g=0;g<ng;g++)if(!dn[g])for(auto&t:T[g]){TG[t.first*2+t.second]=tick*512+g;a=min(a,X(t.first));b=min(b,Y(t.first));c=max(c,X(t.first));d=max(d,Y(t.first));}
  auto H=[&](int n)->float{if(u.plane>=0)return 0;return max(0.,max(a-X(n),X(n)-c))+max(0.,max(b-Y(n),Y(n)-d));};
  priority_queue<Q> q;auto push=[&](int s,float dd,int fr,int n){if(SE[s]!=tick||dd<D[s]-1e-5){SE[s]=tick;D[s]=dd;PR[s]=fr;q.push({dd+H(n)*.999f,s});}};
  for(auto&t:src)for(int m=0;m<4;m++)push((t.first*2+t.second)*4+m,0,-1,t.first);
  int end=-1;bool drop=false;
  while(!q.empty()){Q t=q.top();q.pop();int s=t.s;if(s==SV){end=PR[s];drop=true;break;}int sn=s>>2,dir=s&3,l=sn&1,n=sn>>1;float ds=D[s];if(t.f>ds+H(n)*.999f+1e-3)continue;
   if(u.plane<0&&TG[sn]/512==tick&&!dn[TG[sn]%512]){end=s;break;}
   bool start=PR[s]<0;int op;bool own=inOwn(u,l,n,op);bool ctr=own&&fabs(X(n)-P[op].x)<.031&&fabs(Y(n)-P[op].y)<.031;int x=n%nx,y=n/nx;
   for(int m=0;m<4;m++){if(!start&&(m^dir)==2)continue;if(own&&!ctr&&!start&&m!=dir)continue;if(own&&P[op].ax&&(m&1)!=P[op].ax-1)continue;int A=x+DX[m],B=y+DY[m];if(A<0||B<0||A>=nx||B>=ny)continue;int nn=B*nx+A;int ax=m&1;
     int p2;if(inOwn(u,l,nn,p2)){if(ax==0?fabs(Y(nn)-P[p2].y)>.031:fabs(X(nn)-P[p2].x)>.031)continue;if(P[p2].ax&&P[p2].ax-1!=ax)continue;}
     int k=max(wcls(u,l,nn,ax),wcls(u,l,n,ax));double need=CW[k]+u.clr-1e-4;if(fd(l,nn,u.net)<need||fd(l,n,u.net)<need)continue;int oc=occ[k][l][nn];if(hard&&oc)continue;
     double len=ax?fabs(ys[B]-ys[y]):fabs(xs[A]-xs[x]);float cst=len*(1+his[l][nn])*(1+pf*oc)*reg[u.grp][l][nn]+(!start&&m!=dir?BC*(1+pf*min(oc,3)*.3):0)+edgeP(u,l,n,nn,ax,CW[k]);push((nn*2+l)*4+m,ds+cst,s,nn);}
   if(!own&&viaok(u,n)){int o=ov[u.vc][n]+oh[n];if(!(hard&&o)){float cst=u.vcost*VCm*(1+hv[n])*(1+pf*o);
     if(u.plane>=0){if(inZ(u.plane,X(n),Y(n),VR[u.vc]+.15)&&(SE[SV]!=tick||ds+cst<D[SV])){SE[SV]=tick;D[SV]=ds+cst;PR[SV]=s;q.push({ds+cst,SV});}}
     for(int m=0;m<4;m++)push((n*2+(l^1))*4+m,ds+cst,s,n);}}
  }
  if(end<0)return false;vector<pair<int,int>> path;int e2=end;for(int s=end;s>=0;s=PR[s])path.push_back({s>>3,(s>>2)&1});
  if(drop)u.via.push_back(path[0].first);else{int g=TG[path[0].first*2+path[0].second]%512;dn[g]=1;for(auto&t:T[g])src.push_back(t);}left--;(void)e2;
  vector<int> cur={path[0].second,path[0].first};for(size_t i=1;i<path.size();i++){if(path[i].second!=cur[0]){if(cur.size()>2)u.seg.push_back(cur);u.via.push_back(path[i].first);cur={path[i].second,path[i].first};}else if(path[i].first!=cur.back())cur.push_back(path[i].first);}
  if(cur.size()>2)u.seg.push_back(cur);for(auto&t:path)src.push_back(t);if(u.plane>=0)break;}
 return true;}
int conf(int i){Un&u=U[i];int c=0;for(auto&s:u.seg)for(size_t j=2;j<s.size();j++){int ax=s[j]/nx==s[j-1]/nx?0:1;int k=max(wcls(u,s[0],s[j],ax),wcls(u,s[0],s[j-1],ax));if(occ[k][s[0]][s[j]]||occ[k][s[0]][s[j-1]])c++;}for(int v:u.via)if(ov[u.vc][v])c++;return c;}
int main(int ac,char**av){FILE*f=fopen(av[1],"r");int seed=atoi(av[3]);double TL=atof(av[4]);if(ac>5)VCm=atof(av[5]);if(ac>6)BC=atof(av[6]);auto T0=chrono::steady_clock::now();auto el=[&]{return chrono::duration<double>(chrono::steady_clock::now()-T0).count();};
 fscanf(f,"%lf %lf",&HW,&HH);fscanf(f,"%d",&K);for(int i=0;i<K;i++)fscanf(f,"%lf",&CW[i]);fscanf(f,"%d",&nx);xs.resize(nx);for(auto&v:xs)fscanf(f,"%lf",&v);fscanf(f,"%d",&ny);ys.resize(ny);for(auto&v:ys)fscanf(f,"%lf",&v);N=nx*ny;
 int m;fscanf(f,"%d",&m);S.resize(m);for(auto&s:S)fscanf(f,"%d %d %d %lf %lf %lf %lf %lf",&s.net,&s.ly,&s.kind,&s.x0,&s.y0,&s.x1,&s.y1,&s.r);
 fscanf(f,"%d",&m);P.resize(m);for(auto&p:P)fscanf(f,"%d %d %lf %lf %lf %lf %d",&p.net,&p.l,&p.x,&p.y,&p.hw,&p.hh,&p.ax);
 fscanf(f,"%d",&m);vector<array<double,3>> HO(m);for(auto&h:HO)fscanf(f,"%lf %lf %lf",&h[0],&h[1],&h[2]);
 fscanf(f,"%d",&m);Z.resize(m);for(auto&z:Z){int c;fscanf(f,"%d",&c);z.resize(c);for(auto&a:z){int k;fscanf(f,"%d",&k);a.resize(k);for(auto&q:a)fscanf(f,"%lf %lf",&q.first,&q.second);}}
 for(int g=0;g<8;g++)for(int l=0;l<2;l++)reg[g][l].assign(N,1);fscanf(f,"%d",&m);while(m--){int g,l;double a,b,c,d,w;fscanf(f,"%d %d %lf %lf %lf %lf %lf",&g,&l,&a,&b,&c,&d,&w);box(a,b,c,d,[&](int n){reg[g][l][n]*=w;});}
 fscanf(f,"%d",&m);U.resize(m);int mxn=0;auto nd=[&](double x,double y){int a=min_element(xs.begin(),xs.end(),[&](double p,double q){return fabs(p-x)<fabs(q-x);})-xs.begin(),b=min_element(ys.begin(),ys.end(),[&](double p,double q){return fabs(p-y)<fabs(q-y);})-ys.begin();return b*nx+a;};
 for(auto&u:U){int g;fscanf(f,"%d %d %d %d %d %lf %lf %d",&u.net,&u.cls,&u.plane,&u.grp,&u.vc,&u.clr,&u.vcost,&g);mxn=max(mxn,u.net);u.g.resize(g);for(auto&v:u.g){int c;fscanf(f,"%d",&c);while(c--){char t;fscanf(f," %c",&t);if(t=='p'){int i;fscanf(f,"%d",&i);v.push_back(i);}else{double x,y;int l;fscanf(f,"%lf %lf %d",&x,&y,&l);v.push_back(-((nd(x,y)<<1|l)+1));}}}}fclose(f);
 int nu=U.size();CO.resize(nu);netU.resize(mxn+1);for(int i=0;i<nu;i++)netU[U[i].net].push_back(i);ep.assign(N,0);
 for(int l=0;l<2;l++){d1[l].assign(N,9);d2[l].assign(N,9);n1[l].assign(N,-7);pz[l].assign(N,-1);his[l].assign(N,0);}hv.assign(N,0);dh.assign(N,9);dpad.assign(N,9);oh.assign(N,0);for(int q=0;q<2;q++)ov[q].assign(N,0);for(int k=0;k<K;k++)for(int l=0;l<2;l++)occ[k][l].assign(N,0);
 for(auto&s:S)for(int l=0;l<2;l++)if(s.ly>>l&1){double R=1.3+s.r;box(min(s.x0,s.x1)-R,min(s.y0,s.y1)-R,max(s.x0,s.x1)+R,max(s.y0,s.y1)+R,[&](int n){float d=sdist(X(n),Y(n),s);if(s.net==n1[l][n]){if(d<d1[l][n])d1[l][n]=d;}else if(d<d1[l][n]){d2[l][n]=d1[l][n];d1[l][n]=d;n1[l][n]=s.net;}else if(d<d2[l][n])d2[l][n]=d;if(s.kind==0&&l==0)dpad[n]=min(dpad[n],d);});}
 for(int n=0;n<N;n++){float e=min(HW-fabs(X(n)),HH-fabs(Y(n)))-.15;for(int l=0;l<2;l++)if(e<d1[l][n]){d2[l][n]=d1[l][n];d1[l][n]=e;n1[l][n]=-9;}else if(e<d2[l][n])d2[l][n]=e;}
 for(auto&h:HO)box(h[0]-3,h[1]-3,h[0]+3,h[1]+3,[&](int n){dh[n]=min(dh[n],(float)(hypot(X(n)-h[0],Y(n)-h[1])-h[2]));});
 vector<float> pd[2];for(int l=0;l<2;l++)pd[l].assign(N,9);for(size_t i=0;i<P.size();i++)for(int l=0;l<2;l++)if(P[i].l>>l&1){Pd&p=P[i];double E=.3;box(p.x-p.hw-E,p.y-p.hh-E,p.x+p.hw+E,p.y+p.hh+E,[&](int n){float d=hypot(max(0.,fabs(X(n)-p.x)-p.hw),max(0.,fabs(Y(n)-p.y)-p.hh));if(d<pd[l][n]){pd[l][n]=d;pz[l][n]=i;}});}
 for(int l=0;l<2;l++){nb[l].assign(N,{-1,-1,-1,-1});for(size_t i=0;i<P.size();i++)if(P[i].l>>l&1){Pd&p=P[i];double E=.36;box(p.x-p.hw-E,p.y-p.hh-E,p.x+p.hw+E,p.y+p.hh+E,[&](int n){for(int&q:nb[l][n])if(q<0){q=i;break;}});}}
 D.assign(2*N*4+1,0);PR.assign(2*N*4+1,-1);SE.assign(2*N*4+1,0);TG.assign(2*N,0);
 mt19937 rng(seed);vector<int> ord(nu);for(int i=0;i<nu;i++)ord[i]=i;vector<double> key(nu);
 for(int i=0;i<nu;i++){double a=1e9,b=1e9,c=-1e9,d=-1e9;for(auto&g:U[i].g)for(int id:g){double x=id>=0?P[id].x:X((-id-1)>>1),y=id>=0?P[id].y:Y((-id-1)>>1);a=min(a,x);b=min(b,y);c=max(c,x);d=max(d,y);}key[i]=(U[i].plane>=0?500:0)+(c-a+d-b)*(.7+.6*(rng()%1000)/1000.);}
 stable_sort(ord.begin(),ord.end(),[&](int a,int b){return key[a]<key[b];});
 auto netoff=[&](int i,int d){for(int j:netU[U[i].net])addT(j,d);};
 int it,cu=0,fail=0;double PM=1.35;for(it=0;el()<TL;it++){fail=0;vector<int> todo;if(it<3||it%10==0)todo=ord;else for(int i:ord)if(!U[i].ok||CO[i].bad)todo.push_back(i);
  if(it)shuffle(todo.begin(),todo.end(),rng);
  for(int i:todo){netoff(i,-1);addH(i,-1);U[i].ok=route(i);if(!U[i].ok){fail++;U[i].seg.clear();U[i].via.clear();}cover(i);netoff(i,1);addH(i,1);if(el()>TL)break;}
  cu=0;int cn=0;for(auto&g:netU)if(!g.empty()){for(int j:g)addT(j,-1);for(int j:g){Un&u=U[j];int c=conf(j);addH(j,-1);for(int v:u.via)if(oh[v])c++;addH(j,1);CO[j].bad=c;cn+=c;cu+=c>0;
    if(c){for(auto&s:u.seg)for(size_t q=2;q<s.size();q++){int ax=s[q]/nx==s[q-1]/nx?0:1;int k=max(wcls(u,s[0],s[q],ax),wcls(u,s[0],s[q-1],ax));if(occ[k][s[0]][s[q]])box(X(s[q])-.15,Y(s[q])-.15,X(s[q])+.15,Y(s[q])+.15,[&](int n){his[s[0]][n]+=.25;});}for(int v:u.via)if(ov[u.vc][v]||oh[v])box(X(v)-.15,Y(v)-.15,X(v)+.15,Y(v)+.15,[&](int n){hv[n]+=.5;});}}for(int j:g)addT(j,1);}
  if(it%5==0)printf("it %d pf %.2f 겹침 %d (유닛 %d) 막힘 %d 다시 %zu %.0fs\n",it,pf,cn,cu,fail,todo.size(),el());fflush(stdout);if(cn==0&&fail==0&&it>1)break;pf=min(pf*PM,40.);}
 fail=0;for(auto&u:U)fail+=!u.ok;   // 시간이 다 되어 다시 해 보지 못한 것도 막힘으로 센다
 if(cu==0&&fail==0){hard=true;for(int l=0;l<2;l++)fill(his[l].begin(),his[l].end(),0);fill(hv.begin(),hv.end(),0);for(int p=0;p<3;p++){int nb=0;for(int i:ord){Un old=U[i];netoff(i,-1);addH(i,-1);if(!route(i)){U[i]=old;nb++;}U[i].ok=true;cover(i);netoff(i,1);addH(i,1);}printf("다듬기 %d 실패 %d %.0fs\n",p,nb,el());}}
 FILE*o=fopen(av[2],"w");fprintf(o,"{\"left\":%d,\"units\":[",cu+fail);double L=0;int V=0;for(int i=0;i<nu;i++){Un&u=U[i];fprintf(o,"%s{\"ok\":%d,\"bad\":%d,\"seg\":[",i?",\n":"",(int)u.ok,CO[i].bad);bool c1=true;for(auto&s:u.seg){fprintf(o,"%s[%d",c1?"":",",s[0]);c1=false;for(size_t j=1;j<s.size();j++){int w=0;if(j>1){int ax=s[j]/nx==s[j-1]/nx?0:1;w=max(wcls(u,s[0],s[j],ax),wcls(u,s[0],s[j-1],ax));L+=hypot(X(s[j])-X(s[j-1]),Y(s[j])-Y(s[j-1]));}fprintf(o,",[%.4f,%.4f,%g]",X(s[j]),Y(s[j]),CW[w]*2);}fprintf(o,"]");}fprintf(o,"],\"via\":[");V+=u.via.size();for(size_t j=0;j<u.via.size();j++)fprintf(o,"%s[%.4f,%.4f]",j?",":"",X(u.via[j]),Y(u.via[j]));fprintf(o,"]}");}fprintf(o,"]}");fclose(o);
 printf("끝 seed %d 남은 유닛 %d 막힘 %d 비아 %d 길이 %.0f mm 반복 %d %.0fs\n",seed,cu,fail,V,L,it,el());}
