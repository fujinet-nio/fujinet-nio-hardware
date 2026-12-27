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
# KiCad 10 fixes into the placer's provisional node. Only CommitRouting()
# publishes that node to BOARD; StopRouting() cancels it. Do not infer progress
# from BOARD length or interface add counts before commit.
def replace_once(old, new):
    global cpp
    assert cpp.count(old) == 1, f"Bridge transaction patch no longer matches: {old[:70]}"
    cpp = cpp.replace(old, new, 1)

replace_once('    bool follow( const std::vector<VECTOR2I>& pts )', r"""    bool m_pendingEnd = false;

    bool fixPending( const VECTOR2I& p, PNS::ITEM* end, bool forceFinish,
                     bool report = true )
    {
        auto* placer = router->Placer();
        if( !placer )
            return report ? fail( "fix: no active track placement" ) : false;

        VECTOR2I before = placer->CurrentStart();
        VECTOR2I endpoint = placer->CurrentEnd();
        double beforeLength = netLength( m_routeNet );
        bool complete = router->FixRoute( p, end, forceFinish, false );
        double publishedLength = netLength( m_routeNet ) - beforeLength;
        // The differential placer can publish during FixRoute. Preserve its
        // existing progress criterion; the line placer instead stages a node.
        bool published = mode == PNS::PNS_MODE_ROUTE_DIFF_PAIR
                         && publishedLength > 0.0
                         && publishedLength >= 0.5 * ( p - m_lastFix ).EuclideanNorm() / 1e6;
        VECTOR2I fixed = published ? p : ( complete ? endpoint : placer->CurrentStart() );
        bool advanced = ( fixed - before ).EuclideanNorm() > mm( 0.01 );

        if( !complete && !advanced && !published )
            return report ? fail( "fix: no provisional progress (blocked or zero length)" ) : false;

        m_lastFix = fixed;
        m_pendingEnd = complete && !published;
        if( report )
            printf( "ok staged %s at %.4f %.4f; commit required\n",
                    complete ? "placement end" : "waypoint", fixed.x / 1e6, fixed.y / 1e6 );
        return true;
    }

    bool follow( const std::vector<VECTOR2I>& pts )""")
replace_once(r"""                    double before = netLength( m_routeNet );
                    router->FixRoute( p, nullptr, false, false );
                    double gained = netLength( m_routeNet ) - before;

                    // real progress: new copper of about the distance asked for (a fix can
                    // also just re-commit what was there)
                    if( gained >= 0.5 * ( p - m_lastFix ).EuclideanNorm() / 1e6 )
                    {
                        m_lastFix = p;""", r"""                    if( fixPending( p, nullptr, false, false ) )
                    {""")
replace_once(r'printf( "ok follow reached %.3f %.3f\n",',
             r'printf( "ok follow staged %.3f %.3f; commit required\n",')
replace_once(r"""                int before = iface->m_added;
                bool ok = router->FixRoute( p, end, false, false );
                bool done = !router->RoutingInProgress();
                if( ok || iface->m_added > before )
                    printf( "ok click%s (+%d items)\n", ok ? " complete" : " continuing", iface->m_added - before );
                else
                    fail( "click blocked or partial; inspect saved copper" );
                if( done ) resync();""", '                fixPending( p, end, false );')
replace_once(r"""                int  before = iface->m_added;
                bool ok = router->FixRoute( p, end, cmd == "finish", false );
                bool done = !router->RoutingInProgress();

                if( !ok && iface->m_added == before )
                    fail( cmd + ": nothing fixed (head collides) " + why( router.get() ) );
                else
                    m_lastFix = p, printf( "ok %s (+%d items)\n", done ? "route complete" : "fixed, continuing",
                            iface->m_added - before );

                if( done )
                    resync();""", '                fixPending( p, end, cmd == "finish" );')
replace_once(r"""                if( router->RoutingInProgress() )
                {
                    router->CommitRouting();
                    router->StopRouting();
                }

                resync();
                printf( "ok\n" );""", r"""                int added = iface->m_added, removed = iface->m_removed;
                if( router->RoutingInProgress() )
                    router->CommitRouting(); // also stops routing after publishing placement
                resync();
                printf( "ok committed (+%d -%d items)\n",
                        iface->m_added - added, iface->m_removed - removed );""")

replace_once('else if( cmd == "move" )', '''else if( m_pendingEnd && ( cmd == "move" || cmd == "follow" || cmd == "click"
                                      || cmd == "fix" || cmd == "finish" || cmd == "layer"
                                      || cmd == "via" ) )
            {
                fail( "placement ended: commit or abort before continuing" );
            }
            else if( router->RoutingInProgress() && ( cmd == "start" || cmd == "save" ) )
            {
                fail( "pending route: commit or abort before start/save" );
            }
            else if( cmd == "move" )''')
# The guard must precede start/save dispatch, not just the move branch.
guard_start = cpp.index('            else if( m_pendingEnd &&')
guard_end = cpp.index('            else if( cmd == "move" )', guard_start)
guard = cpp[guard_start:guard_end]
cpp = cpp[:guard_start] + cpp[guard_end:]
# First command is load; insert guards before save, ahead of start/move.
replace_once('            else if( cmd == "save" )', guard + '            else if( cmd == "save" )')
replace_once('                int added = iface->m_added, removed = iface->m_removed;',
             '                m_pendingEnd = false;\n                int added = iface->m_added, removed = iface->m_removed;')
replace_once('''else if( cmd == "abort" )
            {
                router->StopRouting();''', '''else if( cmd == "abort" )
            {
                m_pendingEnd = false;
                router->StopRouting();''')

(dst/'pns_drive.cpp').write_text(cpp)
shutil.copy2(HERE/'stackup_command.h',dst/'stackup_command.h')
base_cmake=subprocess.check_output(['git','-C',str(BASE/'kicad'),'show',
    'HEAD:qa/tools/pns/CMakeLists.txt'],text=True)
(dst/'CMakeLists.txt').write_text(base_cmake+'\n'+(src/'CMakeLists.fragment.txt').read_text())
print('Pinned sources prepared; routing algorithms unchanged.')
