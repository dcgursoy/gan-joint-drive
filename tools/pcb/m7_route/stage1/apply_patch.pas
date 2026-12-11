// Patch routed copper: E|net|layer|x1|y1|x2|y2 removes that exact track (either direction, 0.005 mm), X|net|x|y that
// via; T and V lines add copper as in ../apply_plan.pas. Used for s1fix.plan.txt (the applied plan s1y -> s1z: the
// hole-to-hole and L2 switch-node fixes). Matches are collected first and removed after the iterator is closed.
// Runs in the run_altium_script sandbox (MM, ParseNum, SaveDoc helpers).
var
    Board, It, O, T, V : IDispatch;
    OX, OY, nT, nV, nD, nMiss, i, k : Integer;
    NetNames, Lines, F : TStringList;
    NetObjs, Lst : TInterfaceList;
    Kind : String;
    ax, ay, bx, by, tol : Integer;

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

Board := PCBServer.GetPCBBoardByPath('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
OX := Board.XOrigin; OY := Board.YOrigin; nT := 0; nV := 0; nD := 0; nMiss := 0; tol := MM(0.005);
NetNames := TStringList.Create; NetObjs := TInterfaceList.Create;
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eNetObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
O := It.FirstPCBObject;
while O <> nil do begin NetNames.Add(O.Name); NetObjs.Add(O); O := It.NextPCBObject; end;
Board.BoardIterator_Destroy(It);
Lines := TStringList.Create;
Lines.LoadFromFile('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\tools\pcb\m7_route\stage1\s1fix.plan.txt');
F := TStringList.Create; F.Delimiter := '|'; F.StrictDelimiter := True;
Lst := TInterfaceList.Create;
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eTrackObject, eViaObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
O := It.FirstPCBObject;
while O <> nil do
begin
    if O.Net <> nil then
        for i := 0 to Lines.Count - 1 do
        begin
            F.DelimitedText := Lines[i];
            if (F.Count >= 4) and (F[1] = O.Net.Name) then
            begin
                if (F[0] = 'E') and (O.ObjectId = eTrackObject) then
                begin
                    if O.Layer = LayerOf(F[2]) then
                    begin
                        ax := OX + C(F[3]); ay := OY + C(F[4]); bx := OX + C(F[5]); by := OY + C(F[6]);
                        if ((Abs(O.X1 - ax) < tol) and (Abs(O.Y1 - ay) < tol) and (Abs(O.X2 - bx) < tol) and (Abs(O.Y2 - by) < tol)) or
                           ((Abs(O.X1 - bx) < tol) and (Abs(O.Y1 - by) < tol) and (Abs(O.X2 - ax) < tol) and (Abs(O.Y2 - ay) < tol)) then
                            Lst.Add(O);
                    end;
                end
                else if (F[0] = 'X') and (O.ObjectId = eViaObject) then
                begin
                    if (Abs(O.X - (OX + C(F[2]))) < tol) and (Abs(O.Y - (OY + C(F[3]))) < tol) then Lst.Add(O);
                end;
            end;
        end;
    O := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
PCBServer.PreProcess;
for k := 0 to Lst.Count - 1 do Board.RemovePCBObject(Lst.Items[k]);
nD := Lst.Count;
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
    end;
end;
PCBServer.PostProcess;
Lst.Free; Lines.Free; F.Free; NetNames.Free; NetObjs.Free;
SaveDoc('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
ResultText := 'removed ' + IntToStr(nD) + ', tracks ' + IntToStr(nT) + ', vias ' + IntToStr(nV) + ', unknown nets ' + IntToStr(nMiss) + ', saved';
