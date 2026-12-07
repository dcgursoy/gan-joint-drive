// Board shape for GaN_Joint_Drive.PcbDoc. Script body for the Altium MCP run_altium_script
// sandbox. The board is a circle centred on the board origin, radius RADIUS_MM below:
//   2026-12-06 Phase 3: 34 mm (68 mm board, D-007);
//   2026-12-06 Phase 4: 37 mm (74 mm board, D-026: the real courtyards filled 80 % of 68 mm).
// Two things carry the shape and both are set here, from the same radius:
//   1. Board.BoardOutline: two 180-degree arcs (seg0 from (R,0) 0..180, seg1 from (-R,0)
//      180..360), centred on the board origin.
//   2. The layer-stack region (eRegionObject, Kind 3, on the Multi Layer). The DRC's Board
//      Outline Clearance rule measures against THIS region, not against BoardOutline. A new
//      PcbDoc keeps the template's rectangle here, which made the first Phase 3 coupon DRC
//      flag the whole upper half of the board. It is set to a 720-point polygon of the
//      circle (chord sag R * (1 - cos(0.25 deg)) < 0.4 um).
// Verify: close and reopen the PcbDoc, read seg0 radius and the region back (720 points,
// p0 = (R,0), p180 = (0,R)), then run tools/pcb/drc_coupon.pas with its edge cases moved
// to the new radius.

var
    Board, BO, It, O, Reg, C : IDispatch;
    Seg : TPolySegment;
    i, n, CX, CY : Integer;
    R, A : Double;

Board := PCBServer.GetPCBBoardByPath('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
CX := Board.XOrigin;
CY := Board.YOrigin;
R := MM(37.0);   // RADIUS_MM: change here for a new outline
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
C := PCBServer.PCBContourFactory;
for i := 0 to 719 do
begin
    A := i * Pi / 360;
    C.AddPoint(CX + Round(R * Cos(A)), CY + Round(R * Sin(A)));
end;
PCBServer.PreProcess;
BO := Board.BoardOutline;
Seg := BO.Segments[0];
BO.PointCount := 2;
Seg.Kind := ePolySegmentArc;
Seg.cx := CX;
Seg.cy := CY;
Seg.Radius := R;
Seg.vx := CX + R;
Seg.vy := CY;
Seg.Angle1 := 0;
Seg.Angle2 := 180;
BO.Segments[0] := Seg;
Seg.vx := CX - R;
Seg.vy := CY;
Seg.Angle1 := 180;
Seg.Angle2 := 360;
BO.Segments[1] := Seg;
BO.Invalidate;
BO.Rebuild;
BO.Validate;
PCBServer.SendMessageToRobots(Reg.I_ObjectAddress, c_Broadcast, PCBM_BeginModify, c_NoEventData);
Reg.SetOutlineContour(C);
PCBServer.SendMessageToRobots(Reg.I_ObjectAddress, c_Broadcast, PCBM_EndModify, c_NoEventData);
PCBServer.PostProcess;
SaveDoc('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
ResultText := 'outline seg0 r=' + FmtMM(BO.Segments[0].Radius, 3) + ' mm; region points=' + IntToStr(Reg.MainContour.Count) + ' p0=(' + FmtMM(Reg.MainContour.x(0) - CX, 3) + ',' + FmtMM(Reg.MainContour.y(0) - CY, 3) + ') p180=(' + FmtMM(Reg.MainContour.x(180) - CX, 3) + ',' + FmtMM(Reg.MainContour.y(180) - CY, 3) + ')';
