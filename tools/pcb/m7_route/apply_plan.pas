// Apply a plan file (board_route.py gen ... -> <name>.plan.txt) to GaN_Joint_Drive.PcbDoc in one undo step.
// Lines: T|net|layer|x1|y1|x2|y2|w   V|net|x|y|d|hole   D|net|layer|x1|y1|x2|y2 (delete that net's tracks with
// both ends in the box)   X|net|x|y (delete that net's via there)   M|ref|x|y|rot. mm, board origin. L1/L3/L5/L6.
var
    Board, It, O, T, V : IDispatch;
    OX, OY, nT, nV, nD, nC, nMiss, i, k : Integer;
    NetNames, Lines, F : TStringList;
    NetObjs, Lst : TInterfaceList;
    PlanFile, Kind : String;

function NetOf(Name : String) : IDispatch;
var j : Integer;
begin
    Result := nil;
    j := NetNames.IndexOf(Name);
    if j >= 0 then Result := NetObjs.Items[j] else nMiss := nMiss + 1;
end;

function LayerOf(S : String) : Integer;
begin
    if S = 'L1' then Result := eTopLayer
    else if S = 'L3' then Result := eMidLayer2
    else if S = 'L5' then Result := eMidLayer4
    else Result := eBottomLayer;
end;

function C(S : String) : Integer;
begin
    Result := MM(ParseNum(S));
end;

PlanFile := 'C:\Users\dcgur\AppData\Local\Temp\claude\s\368678173119\scratchpad\PLANNAME.plan.txt';
Board := PCBServer.GetPCBBoardByPath('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
OX := Board.XOrigin; OY := Board.YOrigin; nT := 0; nV := 0; nD := 0; nC := 0; nMiss := 0;
NetNames := TStringList.Create; NetObjs := TInterfaceList.Create;
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eNetObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
O := It.FirstPCBObject;
while O <> nil do
begin
    NetNames.Add(O.Name); NetObjs.Add(O);
    O := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
Lines := TStringList.Create;
Lines.LoadFromFile(PlanFile);
F := TStringList.Create;
F.Delimiter := '|';
F.StrictDelimiter := True;
PCBServer.PreProcess;
for i := 0 to Lines.Count - 1 do
begin
    F.DelimitedText := Lines[i];
    Kind := '';
    if F.Count >= 2 then Kind := F[0];
    if Kind = 'T' then
    begin
        T := PCBServer.PCBObjectFactory(eTrackObject, eNoDimension, eCreate_Default);
        T.X1 := OX + C(F[3]); T.Y1 := OY + C(F[4]); T.X2 := OX + C(F[5]); T.Y2 := OY + C(F[6]);
        T.Width := C(F[7]); T.Layer := LayerOf(F[2]); T.Net := NetOf(F[1]);
        Board.AddPCBObject(T);
        PCBServer.SendMessageToRobots(Board.I_ObjectAddress, c_Broadcast, PCBM_BoardRegisteration, T.I_ObjectAddress);
        nT := nT + 1;
    end
    else if Kind = 'V' then
    begin
        V := PCBServer.PCBObjectFactory(eViaObject, eNoDimension, eCreate_Default);
        V.X := OX + C(F[2]); V.Y := OY + C(F[3]); V.Size := C(F[4]); V.HoleSize := C(F[5]);
        V.LowLayer := eTopLayer; V.HighLayer := eBottomLayer; V.Net := NetOf(F[1]);
        Board.AddPCBObject(V);
        PCBServer.SendMessageToRobots(Board.I_ObjectAddress, c_Broadcast, PCBM_BoardRegisteration, V.I_ObjectAddress);
        nV := nV + 1;
    end
    else if (Kind = 'D') or (Kind = 'X') then
    begin
        Lst := TInterfaceList.Create;
        if Kind = 'D' then
        begin
            It := Board.BoardIterator_Create;
            It.AddFilter_ObjectSet(MkSet(eTrackObject));
            It.AddFilter_LayerSet(MkSet(LayerOf(F[2])));
        end
        else
        begin
            It := Board.BoardIterator_Create;
            It.AddFilter_ObjectSet(MkSet(eViaObject));
            It.AddFilter_LayerSet(AllLayers);
        end;
        It.AddFilter_Method(eProcessAll);
        O := It.FirstPCBObject;
        while O <> nil do
        begin
            if O.Net <> nil then
                if O.Net.Name = F[1] then
                begin
                    if Kind = 'D' then
                    begin
                        if (O.X1 >= OX + C(F[3])) and (O.X1 <= OX + C(F[5])) and (O.X2 >= OX + C(F[3])) and (O.X2 <= OX + C(F[5]))
                           and (O.Y1 >= OY + C(F[4])) and (O.Y1 <= OY + C(F[6])) and (O.Y2 >= OY + C(F[4])) and (O.Y2 <= OY + C(F[6])) then
                            Lst.Add(O);
                    end
                    else if (Abs(O.X - (OX + C(F[2]))) < MM(0.01)) and (Abs(O.Y - (OY + C(F[3]))) < MM(0.01)) then
                        Lst.Add(O);
                end;
            O := It.NextPCBObject;
        end;
        Board.BoardIterator_Destroy(It);
        for k := 0 to Lst.Count - 1 do
            Board.RemovePCBObject(Lst.Items[k]);
        nD := nD + Lst.Count;
        Lst.Free;
    end
    else if Kind = 'M' then
    begin
        O := Board.GetPcbComponentByRefDes(F[1]);
        if O <> nil then
        begin
            PCBServer.SendMessageToRobots(O.I_ObjectAddress, c_Broadcast, PCBM_BeginModify, c_NoEventData);
            O.Rotation := ParseNum(F[4]);
            O.MoveToXY(OX + C(F[2]), OY + C(F[3]));
            PCBServer.SendMessageToRobots(O.I_ObjectAddress, c_Broadcast, PCBM_EndModify, c_NoEventData);
            nC := nC + 1;
        end;
    end;
end;
PCBServer.PostProcess;
k := Lines.Count;
Lines.Free; F.Free; NetNames.Free; NetObjs.Free;
SaveDoc('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
ResultText := 'lines ' + IntToStr(k) + ', parts ' + IntToStr(nC) + ', deleted ' + IntToStr(nD) + ', tracks ' + IntToStr(nT) + ', vias ' + IntToStr(nV) + ', unknown nets ' + IntToStr(nMiss) + ', saved';
