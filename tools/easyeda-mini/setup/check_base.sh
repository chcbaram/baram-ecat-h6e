#!/bin/sh
# 기존 보드와 SoM 의 파일이 커밋된 것과 같은지 본다. 달라져도 되는 것은 문서 목록(.eprj3) 하나뿐이다.  sh setup/check_base.sh
cd "$(dirname "$0")/../../.." && git status --short -- hardware tools/easyeda tools/easyeda-som docs/ethercat-devboard-handoff-v2.md | grep -v -e 'H6E-MINI' -e 'BARAM-ECAT-H6E.eprj3$' && { echo '기존 파일이 바뀜!'; exit 1; }; echo '기존 보드·SoM 파일 그대로'
