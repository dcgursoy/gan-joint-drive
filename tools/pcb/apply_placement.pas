// Moves every top-side part to tools/pcb/placement_top.txt (written from placement.py:
// designator=x_mil|y_mil|rotation, from the board origin). Bottom-side parts are placed with
// the place_components tool, which mirrors them. Script body for run_altium_script.
var
    Board, Comp : IDispatch;
    Map : TStringList;
    i, n, p1, p2 : Integer;
    Ref, V, Missing : String;
    X, Y, R : Double;
Board := PCBServer.GetPCBBoardByPath('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
Map := TStringList.Create;
Map.LoadFromFile('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\tools\pcb\placement_top.txt');
n := 0;
Missing := '';
PCBServer.PreProcess;
for i := 0 to Map.Count - 1 do
begin
    Ref := Map.Names[i];
    V := Map.ValueFromIndex[i];
    p1 := Pos('|', V);
    X := ParseNum(Copy(V, 1, p1 - 1));
    V := Copy(V, p1 + 1, 999);
    p2 := Pos('|', V);
    Y := ParseNum(Copy(V, 1, p2 - 1));
    R := ParseNum(Copy(V, p2 + 1, 999));
    Comp := Board.GetPcbComponentByRefDes(Ref);
    if Comp = nil then
        Missing := Missing + Ref + ' '
    else
    begin
        PCBServer.SendMessageToRobots(Comp.I_ObjectAddress, c_Broadcast, PCBM_BeginModify, c_NoEventData);
        Comp.Rotation := R;
        Comp.MoveToXY(Board.XOrigin + MilsToCoord(X), Board.YOrigin + MilsToCoord(Y));
        PCBServer.SendMessageToRobots(Comp.I_ObjectAddress, c_Broadcast, PCBM_EndModify, c_NoEventData);
        n := n + 1;
    end;
end;
PCBServer.PostProcess;
Map.Free;
Board.ViewManager_FullUpdate;
SaveDoc('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
ResultText := IntToStr(n) + ' placed; missing: ' + Missing;
