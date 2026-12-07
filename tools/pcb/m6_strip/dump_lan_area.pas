// Dump of the EtherCAT area (x -23..27, y 3..36 mm) for the M6 planner: tracks, vias, pads, parts.
// Script body for the Altium MCP run_altium_script sandbox (snapshot=[]); writes lan_area.csv.
var
    Board, It, Obj : IDispatch;
    X0, Y0, BX1, BY1, BX2, BY2 : Integer;
    NetS, Own : String;
    Ax1, Ay1, Ax2, Ay2 : Integer;
Board := PCBServer.GetPCBBoardByPath('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
X0 := Board.XOrigin; Y0 := Board.YOrigin;
BX1 := X0 + MM(-23); BX2 := X0 + MM(27); BY1 := Y0 + MM(3); BY2 := Y0 + MM(36);
List1.Clear;
List1.Add('kind,layer,net,owner,name,x1,y1,x2,y2,w,h,rot,hole');
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eTrackObject, eViaObject, ePadObject, eComponentObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
Obj := It.FirstPCBObject;
while SandboxTick(16) and (Obj <> nil) do
begin
    NetS := '';
    if Obj.ObjectId <> eComponentObject then
        if Obj.Net <> nil then NetS := Obj.Net.Name;
    if Obj.ObjectId = eTrackObject then
    begin
        Ax1 := Obj.X1; Ax2 := Obj.X2; Ay1 := Obj.Y1; Ay2 := Obj.Y2;
        if ((Ax1 >= BX1) and (Ax1 <= BX2) and (Ay1 >= BY1) and (Ay1 <= BY2)) or ((Ax2 >= BX1) and (Ax2 <= BX2) and (Ay2 >= BY1) and (Ay2 <= BY2)) then
            List1.Add('track,' + Layer2String(Obj.Layer) + ',' + NetS + ',,,' + FmtMM(Ax1 - X0, 4) + ',' + FmtMM(Ay1 - Y0, 4) + ',' + FmtMM(Ax2 - X0, 4) + ',' + FmtMM(Ay2 - Y0, 4) + ',' + FmtMM(Obj.Width, 4) + ',,,');
    end
    else if Obj.ObjectId = eViaObject then
    begin
        if (Obj.X >= BX1) and (Obj.X <= BX2) and (Obj.Y >= BY1) and (Obj.Y <= BY2) then
            List1.Add('via,' + Layer2String(Obj.LowLayer) + '-' + Layer2String(Obj.HighLayer) + ',' + NetS + ',,,' + FmtMM(Obj.X - X0, 4) + ',' + FmtMM(Obj.Y - Y0, 4) + ',,,' + FmtMM(Obj.Size, 4) + ',,,' + FmtMM(Obj.HoleSize, 4));
    end
    else if Obj.ObjectId = ePadObject then
    begin
        if (Obj.X >= BX1) and (Obj.X <= BX2) and (Obj.Y >= BY1) and (Obj.Y <= BY2) then
        begin
            Own := '';
            if Obj.Component <> nil then Own := Obj.Component.Name.Text;
            List1.Add('pad,' + Layer2String(Obj.Layer) + ',' + NetS + ',' + Own + ',' + Obj.Name + ',' + FmtMM(Obj.X - X0, 4) + ',' + FmtMM(Obj.Y - Y0, 4) + ',,,' + FmtMM(Obj.TopXSize, 4) + ',' + FmtMM(Obj.TopYSize, 4) + ',' + FmtNum(Obj.Rotation, 1) + ',' + FmtMM(Obj.HoleSize, 4));
        end;
    end
    else if Obj.ObjectId = eComponentObject then
    begin
        if (Obj.X >= BX1) and (Obj.X <= BX2) and (Obj.Y >= BY1) and (Obj.Y <= BY2) then
            List1.Add('comp,' + Layer2String(Obj.Layer) + ',,' + Obj.Name.Text + ',' + Obj.Pattern + ',' + FmtMM(Obj.X - X0, 4) + ',' + FmtMM(Obj.Y - Y0, 4) + ',,,,,' + FmtNum(Obj.Rotation, 1) + ',');
    end;
    Obj := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
List1.SaveToFile('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\tools\pcb\m6_strip\lan_area.csv');
ResultText := 'rows ' + IntToStr(List1.Count);