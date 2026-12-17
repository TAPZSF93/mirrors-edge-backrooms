// Vacancy | offline diffuse lighting for the generated floor.
// Pipe-only console program. Coordinates are in Mirror's Edge world units.
#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <memory>
#include <vector>
#include <thread>
#ifdef _WIN32
#include <io.h>
#include <fcntl.h>
#endif

using namespace std;
struct V {
    float x,y,z;
    float &operator[](int i){return i==0?x:(i==1?y:z);}
    float operator[](int i)const{return i==0?x:(i==1?y:z);}
    V operator+(V v)const{return {x+v.x,y+v.y,z+v.z};}
    V operator-(V v)const{return {x-v.x,y-v.y,z-v.z};}
    V operator*(float s)const{return {x*s,y*s,z*s};}
    V operator*(V s)const{return {x*s.x,y*s.y,z*s.z};}
    V &operator+=(V v){x+=v.x;y+=v.y;z+=v.z;return *this;}
    float dot(V v)const{return x*v.x+y*v.y+z*v.z;}
    float sq()const{return dot(*this);}
    float len()const{return sqrtf(sq());}
    V unit()const{return *this*(1.0f/len());}
    V cross(V v)const{return {y*v.z-z*v.y,z*v.x-x*v.z,x*v.y-y*v.x};}
};
static V mn(V a,V b){return {min(a.x,b.x),min(a.y,b.y),min(a.z,b.z)};}
static V mx(V a,V b){return {max(a.x,b.x),max(a.y,b.y),max(a.z,b.z)};}
static const V ZERO{},ONE{1,1,1};
static float sat(float x){return max(0.f,min(1.f,x));}
static float inv(float x){return fabsf(x)<1e-10f?1e10f:1.0f/x;}
struct Pair {
    V c,d;
    Pair operator+(Pair v)const{return {c+v.c,d+v.d};}
    Pair operator*(float s)const{return {c*s,d*s};}
    Pair operator*(V s)const{return {c*s,d*s};}
    Pair &operator+=(Pair v){c+=v.c;d+=v.d;return *this;}
};
struct Ray {
    V o,i;
    Ray(V a,V d):o(a),i{inv(d.x),inv(d.y),inv(d.z)}{}
};
struct AABB {
    V lo,hi;
    bool hits(const Ray &r,float far)const{
        V a=(lo-r.o)*r.i,b=(hi-r.o)*r.i;
        V x=mn(a,b),y=mx(a,b);
        return max(max(x.x,x.y),max(x.z,0.0f))<=min(min(y.x,y.y),min(y.z,far));
    }
    bool nearest(const Ray &r,float &far,int &side)const{
        V a=(lo-r.o)*r.i,b=(hi-r.o)*r.i;
        V x=mn(a,b),y=mx(a,b);
        float f=max(max(x.x,x.y),x.z);
        if(f<.05f || f>=far || f>min(min(y.x,y.y),y.z))return false;
        int k=x.x==f?0:(x.y==f?1:2);
        far=f;side=k*2+(r.i[k]>0);
        return true;
    }
};
struct InputFace {
    V o,u,v,albedo;
    float gain;
    int w,h;
};
struct Box { AABB box; int sides[6]; };
struct Lamp {
    V pos,watts;
    float sizeX,sizeY,range,off;
};
static_assert(sizeof(Box)==48 && sizeof(InputFace)==60 && sizeof(Lamp)==40);
struct Face : InputFace {
    V ux,vy,normal,iu,iv;
    size_t off;
    vector<int> neighbors;
    V point(int x,int y)const{
        float a=clamp((x+.5f)/w,.002f,.998f);
        float b=clamp((y+.5f)/h,.002f,.998f);
        return o+u*a+v*b+normal*.50f;
    }
    size_t id(int x,int y)const{return off+y*w+x;}
    size_t texel(V p)const{
        V delta=p-o;
        int x=clamp(int(delta.dot(iu)),0,w-1),y=clamp(int(delta.dot(iv)),0,h-1);
        return id(x,y);
    }
};
struct Bvh {
    AABB box;
    int start,n,next;
};
static vector<Box> boxes;
static vector<Face> faces;
static vector<Lamp> lights;
static vector<Bvh> tree;
static vector<Pair> direct,indirect,finalBounce;
static vector<float> shade;
static int quality;
static int build(int a,int b){
    int i=int(tree.size());tree.emplace_back();
    V lo=boxes[a].box.lo,hi=boxes[a].box.hi;
    for(int j=a+1;j<b;j++){lo=mn(lo,boxes[j].box.lo);hi=mx(hi,boxes[j].box.hi);}
    if(b-a<=3){
        tree[i]={{lo,hi},a,b-a,i+1};
    }else{
        V dim=hi-lo;
        int k=(dim.y>dim.x); if(dim.z>dim[k])k=2;
        float threshold=(lo[k]+hi[k])*.5f;
        auto it=partition(boxes.begin()+a,boxes.begin()+b,[&](const Box &x){return x.box.hi[k]+x.box.lo[k]<threshold*2;});
        int h=int(it-boxes.begin());
        if(h<=a+(b-a)/7||h>=b-(b-a)/7) {
            h=(a+b)/2;
            nth_element(boxes.begin()+a,boxes.begin()+h,boxes.begin()+b,[&](const Box& x,const Box& y){return x.box.hi[k]+x.box.lo[k]<y.box.hi[k]+y.box.lo[k];});
        }
        build(a,h);build(h,b);
        tree[i]={{lo,hi},a,0,int(tree.size())};
    }
    return i;
}
static bool blocked(V p,V v) {
    Ray r(p,v);
    for(int i=0;i<(int)tree.size();){
        const Bvh &t=tree[i];
        if(!t.box.hits(r,.99995f)){i=t.next;continue;}
        for(int j=t.start;j<t.start+t.n;j++)if(boxes[j].box.hits(r,.99995f))return true;
        ++i;
    }
    return false;
}
static int trace(V p,V v,float &dist){
    Ray r(p,v);
    int face=-1,side=0;
    for(int i=0;i<(int)tree.size();){
        const Bvh &t=tree[i];
        if(!t.box.hits(r,dist)){i=t.next;continue;}
        for(int j=t.start;j<t.start+t.n;j++){
            if(boxes[j].box.nearest(r,dist,side))face=boxes[j].sides[side];
        }
        ++i;
    }
    return face;
}
static Pair light(const Face &f,V pos) {
    Pair sum{};
    for(int i:f.neighbors) {
        const Lamp &l=lights[i];
        V d=l.pos-pos;
        float front=d.dot(f.normal);
        if(front<=0)continue;
        float ds=d.sq(),cut=1.f-ds/(l.range*l.range);
        if(cut<=0.f)continue;
        float dist=sqrtf(ds);
        // Wide, slightly diffused ceiling fittings with a small sideways throw.
        float facing=front/(dist+1);
        float incident=l.sizeX>=0?.51f+.49f*max(0.f,d.z)/(dist+1):1.f;
        float scale=facing*incident*cut*cut*103000.f/(ds+24500.f);
        if(scale<=.001f)continue;
        int n=1;
        if(quality>0 && scale>.025f && (fabsf(l.sizeX)+l.sizeY)>1) n=quality==1?3:5;
        int vis=0;
        for(int k=0;k<n;k++){
            static constexpr float dx[5]={0,.66f,-.66f,.52f,-.52f},dy[5]={0,-.55f,.55f,.60f,-.60f};
            V r=d+V{dx[k]*fabsf(l.sizeX),dy[k]*l.sizeY,0};
            if(!blocked(pos,r))++vis;
        }
        V c=l.watts*(scale*float(vis)/n);
        sum.c+=c;sum.d+=c*l.off;
    }
    return sum;
}
static V hemisphere[3][80];
static int nsamples[3]={10,22,38};
static void init_rays(){
    for(int a=0;a<3;++a)for(int t=0;t<nsamples[a];++t){
        float z=(t+.35f)/nsamples[a],r=sqrtf(z),theta=t*2.39996323f+.642f;
        hemisphere[a][t]={r*cosf(theta),r*sinf(theta),sqrtf(1-z)};
    }
}
static Pair gather(const Face& f,V p,size_t id,bool second,const Pair* from){
    uint32_t h=uint32_t(id)*0x9e3779b9u;
    h^=h>>15;h*=0x7feb352du;h^=h>>16;
    float phi=(h%65536)*.0000958738f;
    float x=cosf(phi),y=sinf(phi);
    V a=f.ux*x+f.vy*y,b=f.vy*x-f.ux*y;
    int level=second?max(0,quality-1):quality;
    int n=nsamples[level];
    float ao=0;Pair s{};
    for(int k=0;k<n;++k){
        V r=hemisphere[level][k];
        V v=a*r.x+b*r.y+f.normal*r.z;
        float dist=second?1000:1360;
        int surf=trace(p,v,dist);
        if(!second){
            float occ=max(0.f,1.f-dist/139);
            ao+=occ*occ;
        }
        if(surf>=0){
            const Face &g=faces[surf];size_t q=g.texel(p+v*dist);
            float attenuation=max(.0f,1.f-dist/1700);
            s+=from[q]*(g.albedo*attenuation);
        }
    }
    if(!second)shade[id]=1.f-ao*(.92f/n);
    return s*((second?.96f:1.09f)/n);
}
template<class Fn> void parallel_for(int n,Fn fn) {
    atomic<int> next{0};
    auto work=[&](){for(;;){int i=next.fetch_add(1,memory_order_relaxed);if(i>=n)break;fn(i);}};
    vector<thread> pool;
    int count=clamp(int(thread::hardware_concurrency())-3,2,12);
    for(int i=1;i<count;i++)pool.emplace_back(work);
    work();for(auto &th:pool)th.join();
}
static void blur(vector<Pair> &src,int rad){
    vector<Pair> tmp(src.size());
    for(int pass=0;pass<2;pass++){
        parallel_for(int(faces.size()),[&](int i){
            auto &f=faces[i];
            for(int y=0;y<f.h;y++)for(int x=0;x<f.w;x++){
                Pair s{};float wt=0;
                for(int z=-rad;z<=rad;z++){
                    int b=x+(pass?0:z),c=y+(pass?z:0);
                    if(b<0||c<0||b>=f.w||c>=f.h)continue;
                    float w=rad+1-abs(z);
                    s+=src[f.id(b,c)]*w;wt+=w;
                }
                tmp[f.id(x,y)]=s*(1.f/wt);
            }
        });
        src.swap(tmp);
    }
}
static uint8_t encode(float v){
    return (uint8_t)clamp(int(255.f*powf(max(0.f,v),1.f/2.2f)+.5f),0,255);
}
static uint32_t rgba(V x){
    return 0xff000000u|(uint32_t(encode(x.x))<<16)|(uint32_t(encode(x.y))<<8)|uint32_t(encode(x.z));
}
static V finish(V light,V bounce,V next,float ao,float gain){
    V a=light+bounce+next;
    // A little diffuse fill preserves detail inside unlit bays.
    a+=V{.019f,.0165f,.0125f};
    a=a*gain*ao;
    for(int k=0;k<3;k++){
        float x=a[k];
        a[k]=x>.74f?.74f+.25f*(1.f-1.f/(1.f+4.f*(x-.74f))):x;
    }
    return a;
}
static void readn(void *data,size_t bytes){
    if(bytes && fread(data,1,bytes,stdin)!=bytes)exit(12);
}
int main(){
#ifdef _WIN32
    _setmode(_fileno(stdin),_O_BINARY);
    _setmode(_fileno(stdout),_O_BINARY);
#endif
    int header[5];readn(header,sizeof(header));
    if(header[0]!=0x504d4c42 || header[1]<1||header[1]>100000||header[2]<1||header[2]>150000||header[3]<0||header[3]>8000)return 2;
    quality=clamp(header[4],0,2);
    boxes.resize(header[1]);faces.resize(header[2]);lights.resize(header[3]);
    readn(boxes.data(),boxes.size()*sizeof(Box));
    readn(lights.data(),lights.size()*sizeof(Lamp));
    for(auto &b:boxes)for(int f:b.sides)if(f< -1||f>=(int)faces.size())return 4;
    size_t total=0;
    for(auto &f:faces){
        readn((InputFace*)&f,sizeof(InputFace));
        if(f.w<1||f.h<1||f.w>4096||f.h>4096||f.u.sq()<.001f||f.v.sq()<.001f)return 3;
        // Reveals at a round opening and the spandrels over arches can
        // be skewed. Use an orthonormal frame to sample the hemisphere,
        // but project hits onto the actual (possibly skew) lightmap basis.
        V area=f.u.cross(f.v);
        if(area.sq()<1e-10f)return 3;
        f.ux=f.u.unit();f.normal=area.unit();f.vy=f.normal.cross(f.ux);
        f.iu=f.v.cross(area)*(f.w/area.sq());
        f.iv=area.cross(f.u)*(f.h/area.sq());
        f.off=total;total+=f.w*f.h;
        if(total>17000000)return 5;
        V half=(f.u+f.v)*.5f,mid=f.o+half;
        V size=mx(half,half*-1.f);
        V other=(f.u-f.v)*.5f;
        size=mx(size,mx(other,other*-1.f));
        for(int i=0;i<(int)lights.size();i++){
            auto &l=lights[i];
            V d=l.pos-mid;
            if(d.dot(f.normal)<0)continue;
            V gap=mx(ZERO,V{fabsf(d.x),fabsf(d.y),fabsf(d.z)}-size);
            if(gap.sq()<=l.range*l.range)f.neighbors.push_back(i);
        }
    }
    tree.reserve(boxes.size()*2);
    build(0,(int)boxes.size());init_rays();
    direct.resize(total);indirect.resize(total);shade.resize(total);finalBounce.resize(total);
    // Tile large ceilings and floors to distribute work evenly across cores.
    // Each bounce reads one complete, immutable image and writes a fresh one.
    struct Rows {int face,lo,hi;};
    vector<Rows> jobs;
    for(int j=0;j<(int)faces.size();j++){
        auto &f=faces[j];int stride=max(1,1024/f.w);
        for(int y=0;y<f.h;y+=stride)jobs.push_back({j,y,min(y+stride,f.h)});
    }
    auto pass=[&](int p){
        const Pair* input=(p==2)?indirect.data():direct.data();
        parallel_for(int(jobs.size()),[&](int i){
            auto block=jobs[i];
            auto &f=faces[block.face];
            for(int y=block.lo;y<block.hi;y++)for(int x=0;x<f.w;x++){
                V pos=f.point(x,y);size_t id=f.id(x,y);
                if(!p)direct[id]=light(f,pos);
                else if(p==1) indirect[id]=gather(f,pos,id,false,input);
                else finalBounce[id]=gather(f,pos,id,true,input);
            }
        });
    };
    pass(0);pass(1);blur(indirect,2);
    if(quality>=1){pass(2);blur(finalBounce,3);}
    vector<uint32_t> out(2*total);
    parallel_for(int(faces.size()),[&](int j){
        auto &f=faces[j];
        for(int y=0;y<f.h;y++)for(int x=0;x<f.w;x++){
            size_t i=f.id(x,y);
            float aa=0,wt=0;
            for(int a=max(0,y-1);a<=min(f.h-1,y+1);a++)
                for(int b=max(0,x-1);b<=min(f.w-1,x+1);b++){
                    float w=(a==y?3.f:1.f)*(b==x?3.f:1.f);
                    aa+=shade[f.id(b,a)]*w;wt+=w;
                }
            float ao=max(.18f,aa/wt);ao*=ao;
            out[i]=rgba(finish(direct[i].c,indirect[i].c,finalBounce[i].c,ao,f.gain));
            out[i+total]=rgba(finish(direct[i].d,indirect[i].d,finalBounce[i].d,ao,f.gain));
        }
    });
    return fwrite(out.data(),sizeof(uint32_t),out.size(),stdout)==out.size()?0:6;
}
