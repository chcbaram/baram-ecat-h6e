#!/bin/zsh
# route/go.sh <시드...>: 커넥터 핀 고르기 -> 핀 고정 후 다시 풀기 -> 따로 검사. 여섯 시드를 함께 돌려 1분쯤. 결과는 build/route/<시드>/
cd ${0:h}; export VAR=V NW=.1; B=$PWD/../build/route; mkdir -p $B; [[ $B/pf -nt pf.cpp ]] || c++ -O3 -std=c++17 pf.cpp -o $B/pf || exit 1
run(){ local d=$B/$1/; mkdir -p $d; export OUTD=$d; python3 run.py wild $1 >/dev/null; WILD=1 $B/pf ${d}Vw$1.txt ${d}Vw$1.out $1 4000 50 8 .5 1.2 15 > $d/log; python3 run.py fix $1 > $d/fix.log; PF0=3 $B/pf ${d}Vs$1.txt ${d}Vs$1.out $1 4000 25 8 .5 1.2 15 .25 ${d}Vs$1.txt.prev > $d/log2; python3 run.py out $1 > $d/res; echo "$1 $(tail -1 $d/log)"; tail -n +2 $d/res; }
for S in $@; do ( run $S ) & done; wait
