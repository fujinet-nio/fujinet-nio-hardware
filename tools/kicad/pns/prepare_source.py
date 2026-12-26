#!/usr/bin/env python3
"""Install the pinned upstream bridge plus our narrow native stackup command."""
from pathlib import Path
import shutil
import subprocess

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[2]
BASE=REPO/'.local-tools/pns'
pins=[('bridge','https://github.com/PabloSoage/kicad-pcb-routing-tools.git',
       '0e080ddfaf3833b3b4bcd2acc21182fd9bb23331'),
      ('kicad','https://gitlab.com/kicad/code/kicad.git',
       'e432beac2668303194ba2040274f9e5efe773fc0')]
BASE.mkdir(parents=True,exist_ok=True)
for name,url,revision in pins:
    dest=BASE/name
    if not (dest/'.git').exists():
        subprocess.run(['git','init',str(dest)],check=True)
        subprocess.run(['git','-C',str(dest),'remote','add','origin',url],check=True)
        subprocess.run(['git','-C',str(dest),'fetch','--depth','1','origin',revision],check=True)
        subprocess.run(['git','-C',str(dest),'checkout','--detach','FETCH_HEAD'],check=True)
    assert subprocess.check_output(['git','-C',str(dest),'rev-parse','HEAD'],text=True).strip()==revision
src=BASE/'bridge/layout/pnsdrive';dst=BASE/'kicad/qa/tools/pns'
cpp=(src/'pns_drive.cpp').read_text()
cpp=cpp.replace('class DRIVE_IFACE','#include "stackup_command.h"\n\nclass DRIVE_IFACE',1)
cpp=cpp.replace('else if( cmd == "policy" )', '''else if( cmd == "stackup" )
            {
                ss >> a;
                if( !apply_stackup( *board, a ) ) fail( "stackup specification rejected" );
            }
            else if( cmd == "policy" )''',1)
cpp=cpp.replace('else if( cmd == "fix" || cmd == "finish" )', '''else if( cmd == "click" )
            {
                ss >> x >> y;
                VECTOR2I p( mm( x ), mm( y ) );
                PNS::ITEM* end = pick( p, -1, m_routeNet, PNS::ITEM::SOLID_T | PNS::ITEM::VIA_T
                                                          | PNS::ITEM::SEGMENT_T | PNS::ITEM::ARC_T );
                router->Move( p, end );
                int before = iface->m_added;
                bool ok = router->FixRoute( p, end, false, false );
                bool done = !router->RoutingInProgress();
                if( ok || iface->m_added > before )
                    printf( "ok click%s (+%d items)\\n", ok ? " complete" : " continuing", iface->m_added - before );
                else
                    fail( "click blocked or partial; inspect saved copper" );
                if( done ) resync();
            }
            else if( cmd == "fix" || cmd == "finish" )''',1)
(dst/'pns_drive.cpp').write_text(cpp)
shutil.copy2(HERE/'stackup_command.h',dst/'stackup_command.h')
base_cmake=subprocess.check_output(['git','-C',str(BASE/'kicad'),'show',
    'HEAD:qa/tools/pns/CMakeLists.txt'],text=True)
(dst/'CMakeLists.txt').write_text(base_cmake+'\n'+(src/'CMakeLists.fragment.txt').read_text())
print('Pinned sources prepared; routing algorithms unchanged.')
