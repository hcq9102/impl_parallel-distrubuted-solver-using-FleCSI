// Independent serial Poisson correctness reference, not a performance backend.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

int main(int argc, char** argv) {
    try {
        int nx=32, ny=32, max_iter=100000, check_every=20;
        double tolerance=1e-8;
        for(int i=1;i<argc;i+=2) {
            if(i+1==argc) throw std::runtime_error("missing option value");
            std::string key=argv[i], value=argv[i+1];
            if(key=="--nx") nx=std::stoi(value);
            else if(key=="--ny") ny=std::stoi(value);
            else if(key=="--max-iter") max_iter=std::stoi(value);
            else if(key=="--check-every") check_every=std::stoi(value);
            else if(key=="--tolerance") tolerance=std::stod(value);
            else throw std::runtime_error("unknown option: "+key);
        }
        if(nx<1 || ny<1 || max_iter<1 || check_every<1 ||
           !std::isfinite(tolerance) || tolerance<=0)
            throw std::runtime_error("invalid dimensions or convergence settings");
        const int stride=nx+2;
        std::vector<double> u(static_cast<size_t>(ny+2)*stride,0.0), next=u, rhs=u, exact=u;
        auto idx=[&](int y,int x){return static_cast<size_t>(y)*stride+x;};
        const double pi=std::acos(-1.0), hx=1.0/(nx+1), hy=1.0/(ny+1);
        const double ax=1/(hx*hx), ay=1/(hy*hy), diag=2*(ax+ay);
        const double eigen=2*ax*(1-std::cos(pi*hx))+2*ay*(1-std::cos(pi*hy));
        double rhs2=0;
        for(int y=1;y<=ny;y++) for(int x=1;x<=nx;x++){
            auto k=idx(y,x);
            exact[k]=std::sin(pi*x*hx)*std::sin(pi*y*hy);
            rhs[k]=eigen*exact[k];
            rhs2+=rhs[k]*rhs[k];
        }
        const auto start=std::chrono::steady_clock::now();
        double residual=1.0;
        int iterations=0;
        for(int it=1;it<=max_iter;it++){
            for(int y=1;y<=ny;y++) for(int x=1;x<=nx;x++){
                auto k=idx(y,x);
                next[k]=(rhs[k]+ax*(u[k-1]+u[k+1])+ay*(u[k-stride]+u[k+stride]))/diag;
            }
            u.swap(next);
            iterations=it;
            if(it%check_every==0 || it==max_iter){
                double sum=0;
                for(int y=1;y<=ny;y++) for(int x=1;x<=nx;x++){
                    auto k=idx(y,x);
                    double r=rhs[k]-(diag*u[k]-ax*(u[k-1]+u[k+1])-ay*(u[k-stride]+u[k+stride]));
                    sum+=r*r;
                }
                residual=std::sqrt(sum/rhs2);
                if(residual<=tolerance) break;
            }
        }
        const double seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
        double error=0;
        for(int y=1;y<=ny;y++) for(int x=1;x<=nx;x++)
            error=std::max(error,std::abs(u[idx(y,x)]-exact[idx(y,x)]));
        std::cout<<std::setprecision(16)
                 <<"BENCHMARK_RESULT {\"reference_mode\":\"serial\",\"solver_seconds\":"<<seconds
                 <<",\"iterations\":"<<iterations<<",\"relative_residual\":"<<residual
                 <<",\"max_abs_error\":"<<error<<"}\n";
        return residual<=tolerance?0:2;
    } catch(const std::exception& e) {std::cerr<<e.what()<<"\n";return 1;}
}
