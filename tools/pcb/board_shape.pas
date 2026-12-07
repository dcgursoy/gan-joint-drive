// Board shape for GaN_Joint_Drive.PcbDoc (Phase 3, 2026-12-06).
// Script body for the Altium MCP run_altium_script sandbox.
//
// The board is a 68 mm circle centred on the board origin. Two things carry
// that shape and both must agree:
//   1. Board.BoardOutline: two 180-degree arcs of radius 34 mm (drawn in
//      Phase 3; read back as seg0 v=(34,0) 0..180, seg1 v=(-34,0) 180..360).
//   2. The layer-stack region (eRegionObject, Kind 3, on the Multi Layer).
//      The DRC's Board Outline Clearance rule measures against THIS region,
//      not against BoardOutline. A new PcbDoc keeps the template's rectangle
//      here (-101.6..50.8 x -101.6..0 mm), which made the first coupon DRC flag
//      the whole upper half of the board.
// This script sets (2) to a 720-point polygon of the 34 mm circle (chord sag
// 34 mm * (1 - cos(0.25 deg)) = 0.3 um). Re-run it whenever the outline changes.
// Verify: close and reopen the PcbDoc, read the Kind 3 region back
// (expect 720 points, p0 = (34,0), p180 = (0,34)), and run the DRC coupon
// (tools/pcb/drc_coupon.pas): only case 5 may hit the outline rule.

var
    Board, It, O, Reg, C : IDispatch;
    i, n : Integer;
    R, A : Double;

Board := PCBServer.GetPCBBoardByPath('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
Reg := nil;
n := 0;
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eRegionObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
O := It.FirstPCBObject;
while O <> nil do
begin
    if (O.Kind = 3) and (O.Layer = eMultiLayer) then
    begin
        Reg := O;
        n := n + 1;
    end;
    O := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
if n <> 1 then
begin
    ResultText := 'expected one layer-stack region, found ' + IntToStr(n);
    Exit;
end;
R := MM(34);
C := PCBServer.PCBContourFactory;
for i := 0 to 719 do
begin
    A := i * Pi / 360;
    C.AddPoint(Board.XOrigin + Round(R * Cos(A)), Board.YOrigin + Round(R * Sin(A)));
end;
PCBServer.PreProcess;
PCBServer.SendMessageToRobots(Reg.I_ObjectAddress, c_Broadcast, PCBM_BeginModify, c_NoEventData);
Reg.SetOutlineContour(C);
PCBServer.SendMessageToRobots(Reg.I_ObjectAddress, c_Broadcast, PCBM_EndModify, c_NoEventData);
PCBServer.PostProcess;
SaveDoc('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
ResultText := 'points=' + IntToStr(Reg.MainContour.Count) + ' p0=(' + FmtMM(Reg.MainContour.x(0) - Board.XOrigin, 3) + ',' + FmtMM(Reg.MainContour.y(0) - Board.YOrigin, 3) + ') p180=(' + FmtMM(Reg.MainContour.x(180) - Board.XOrigin, 3) + ',' + FmtMM(Reg.MainContour.y(180) - Board.YOrigin, 3) + ')';
