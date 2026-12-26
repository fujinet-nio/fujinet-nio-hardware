// SPDX-License-Identifier: GPL-3.0-or-later
// Narrow native KiCad API adapter; no PCB text serialization.
#include <board_stackup_manager/board_stackup.h>
#include <map>

static bool apply_stackup( BOARD& board, const std::string& file )
{
    struct Spec { double thickness, er; std::string material; };
    std::map<std::string, Spec> specs;
    std::ifstream input( file );
    std::string line;
    if( !input ) return false;
    while( std::getline( input, line ) )
    {
        if( line.empty() || line[0] == '#' ) continue;
        std::istringstream ss( line );
        std::string key;
        Spec spec;
        if( !(ss >> key >> spec.thickness >> spec.er >> spec.material) ) return false;
        if( spec.thickness <= 0 || spec.er < 1 ) return false;
        specs[key] = spec;
    }
    auto& settings = board.GetDesignSettings();
    auto& stack = settings.GetStackupDescriptor();
    stack.RemoveAll();
    stack.BuildDefaultStackupList( &settings );
    int matched = 0;
    for( auto* item : stack.GetList() )
    {
        if( !item->IsEnabled() ) continue;
        std::string key = item->GetType() == BS_ITEM_TYPE_DIELECTRIC
            ? "dielectric" + std::to_string( item->GetDielectricLayerId() )
            : board.GetLayerName( item->GetBrdLayerId() ).ToStdString();
        auto found = specs.find( key );
        if( found == specs.end() ) continue;
        const auto& spec = found->second;
        item->SetThickness( mm( spec.thickness ) );
        if( item->HasEpsilonRValue() ) item->SetEpsilonR( spec.er );
        if( item->IsMaterialEditable() ) item->SetMaterial( spec.material );
        if( item->GetType() == BS_ITEM_TYPE_DIELECTRIC )
        {
            item->SetThicknessLocked( true );
            item->SetTypeName( key == "dielectric2" ? "core" : "prepreg" );
        }
        printf( "ok stackup %s %.6f mm Er %.3f\n", key.c_str(), spec.thickness, spec.er );
        ++matched;
    }
    if( matched != (int)specs.size() ) return false;
    settings.m_HasStackup = true;
    settings.SetBoardThickness( stack.BuildBoardThicknessFromStackup() );
    printf( "ok stackup total %.6f mm\n", settings.GetBoardThickness() / 1e6 );
    return true;
}
