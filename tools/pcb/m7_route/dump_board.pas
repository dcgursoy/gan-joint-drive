var
    Board, It, Obj, Seg : IDispatch;
    X0, Y0, i : Integer;
    NetS, Own, Pts : String;

function PM(V : Integer) : String;
begin
    Result := FmtMM(V, 4);
end;

Board := PCBServer.GetPCBBoardByPath('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
X0 := Board.XOrigin; Y0 := Board.YOrigin;
List1.Clear;
List1.Add('kind|layer|net|owner|name|x1|y1|x2|y2|w|h|rot|hole|shape|extra');
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eTrackObject, eArcObject, eViaObject, ePadObject, eComponentObject, eRegionObject, ePolyObject, eFillObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
Obj := It.FirstPCBObject;
while SandboxTick(40) and (Obj <> nil) do
begin
    NetS := '';
    if (Obj.ObjectId <> eComponentObject) then
        if Obj.Net <> nil then NetS := Obj.Net.Name;
    if Obj.ObjectId = eTrackObject then
    begin
        if not Obj.InPolygon then
            List1.Add('track|' + Layer2String(Obj.Layer) + '|' + NetS + '|||' + PM(Obj.X1 - X0) + '|' + PM(Obj.Y1 - Y0) + '|' + PM(Obj.X2 - X0) + '|' + PM(Obj.Y2 - Y0) + '|' + PM(Obj.Width) + '||||');
    end
    else if Obj.ObjectId = eArcObject then
    begin
        if not Obj.InPolygon then
            List1.Add('arc|' + Layer2String(Obj.Layer) + '|' + NetS + '|||' + PM(Obj.XCenter - X0) + '|' + PM(Obj.YCenter - Y0) + '|' + FmtNum(Obj.StartAngle, 3) + '|' + FmtNum(Obj.EndAngle, 3) + '|' + PM(Obj.LineWidth) + '|' + PM(Obj.Radius) + '|||');
    end
    else if Obj.ObjectId = eViaObject then
        List1.Add('via|' + Layer2String(Obj.LowLayer) + '-' + Layer2String(Obj.HighLayer) + '|' + NetS + '|||' + PM(Obj.X - X0) + '|' + PM(Obj.Y - Y0) + '|||' + PM(Obj.Size) + '|||' + PM(Obj.HoleSize) + '||')
    else if Obj.ObjectId = ePadObject then
    begin
        Own := '';
        if Obj.Component <> nil then Own := Obj.Component.Name.Text;
        List1.Add('pad|' + Layer2String(Obj.Layer) + '|' + NetS + '|' + Own + '|' + Obj.Name + '|' + PM(Obj.X - X0) + '|' + PM(Obj.Y - Y0) + '|||' + PM(Obj.TopXSize) + '|' + PM(Obj.TopYSize) + '|' + FmtNum(Obj.Rotation, 2) + '|' + PM(Obj.HoleSize) + '|' + IntToStr(Obj.TopShape) + '|' + PM(Obj.BotXSize) + ';' + PM(Obj.BotYSize));
    end
    else if Obj.ObjectId = eComponentObject then
        List1.Add('comp|' + Layer2String(Obj.Layer) + '||' + Obj.Name.Text + '|' + Obj.Pattern + '|' + PM(Obj.X - X0) + '|' + PM(Obj.Y - Y0) + '|||||' + FmtNum(Obj.Rotation, 2) + '|||')
    else if Obj.ObjectId = eFillObject then
        List1.Add('fill|' + Layer2String(Obj.Layer) + '|' + NetS + '|||' + PM(Obj.X1Location - X0) + '|' + PM(Obj.Y1Location - Y0) + '|' + PM(Obj.X2Location - X0) + '|' + PM(Obj.Y2Location - Y0) + '|||' + FmtNum(Obj.Rotation, 2) + '|||')
    else if Obj.ObjectId = eRegionObject then
    begin
        if not Obj.InPolygon then
        begin
            Own := '';
            if Obj.Component <> nil then Own := Obj.Component.Name.Text;
            Pts := '';
            for i := 0 to Obj.MainContour.Count - 1 do
                Pts := Pts + PM(Obj.MainContour.x[i] - X0) + ',' + PM(Obj.MainContour.y[i] - Y0) + ';';
            List1.Add('region|' + Layer2String(Obj.Layer) + '|' + NetS + '|' + Own + '|' + IntToStr(Ord(Obj.IsKeepout)) + '||||||||||' + Pts);
        end;
    end
    else if Obj.ObjectId = ePolyObject then
    begin
        Pts := '';
        for i := 0 to Obj.PointCount - 1 do
        begin
            Seg := Obj.Segments[i];
            Pts := Pts + PM(Seg.vx - X0) + ',' + PM(Seg.vy - Y0) + ';';
        end;
        List1.Add('poly|' + Layer2String(Obj.Layer) + '|' + NetS + '||' + Obj.Name + '||||||||||' + Pts);
    end;
    Obj := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
List1.SaveToFile('C:\Users\dcgur\AppData\Local\Temp\claude\s\368678173119\scratchpad\board_full.psv');
ResultText := 'rows ' + IntToStr(List1.Count);