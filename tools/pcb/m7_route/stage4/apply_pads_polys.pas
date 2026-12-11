// D-049 (stage 4): set the U301 PWM pad nets (P|ref|pin|net) and replace pour outlines (G|poly|x|y, in order) from
// s4_pads_polys.txt. Pads and polygons are collected first and edited after the iterators are closed: editing a
// polygon inside a board iterator makes the iterator return it again and again.
// Runs in the run_altium_script sandbox (MM, ParseNum, SaveDoc helpers), like apply_plan.pas.
var
    Board, It, P, Cmp, PIt, Pd, N, Q : IDispatch;
    Seg : TPolySegment;
    OX, OY, nP, nPad, nChg, i, j, k, Cnt : Integer;
    Names, Lines, F, PolyNames : TStringList;
    Objs, Polys, PadList, PadNet : TInterfaceList;
Board := PCBServer.GetPCBBoardByPath('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
OX := Board.XOrigin; OY := Board.YOrigin; nP := 0; nPad := 0; nChg := 0;
Names := TStringList.Create; Objs := TInterfaceList.Create;
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eNetObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
N := It.FirstPCBObject;
while N <> nil do begin Names.Add(N.Name); Objs.Add(N); N := It.NextPCBObject; end;
Board.BoardIterator_Destroy(It);
PolyNames := TStringList.Create; Polys := TInterfaceList.Create;
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(ePolyObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
P := It.FirstPCBObject;
while P <> nil do
begin
    if ((P.Name = 'PH_V') or (P.Name = 'PH_U')) and (P.Layer = eTopLayer) then begin PolyNames.Add(P.Name); Polys.Add(P); end;
    P := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
Lines := TStringList.Create;
Lines.LoadFromFile('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\tools\pcb\m7_route\stage4\s4_pads_polys.txt');
F := TStringList.Create; F.Delimiter := '|'; F.StrictDelimiter := True;
PadList := TInterfaceList.Create; PadNet := TInterfaceList.Create;
for i := 0 to Lines.Count - 1 do
begin
    F.DelimitedText := Lines[i];
    if (F.Count = 4) and (F[0] = 'P') then
    begin
        Cmp := Board.GetPcbComponentByRefDes(F[1]);
        j := Names.IndexOf(F[3]);
        if (Cmp <> nil) and (j >= 0) then
        begin
            PIt := Cmp.GroupIterator_Create;
            PIt.AddFilter_ObjectSet(MkSet(ePadObject));
            Pd := PIt.FirstPCBObject;
            while Pd <> nil do
            begin
                if Pd.Name = F[2] then begin PadList.Add(Pd); PadNet.Add(Objs.Items[j]); end;
                Pd := PIt.NextPCBObject;
            end;
            Cmp.GroupIterator_Destroy(PIt);
        end
        else ResultText := ResultText + 'missing ' + Lines[i] + '; ';
    end;
end;
PCBServer.PreProcess;
for k := 0 to PadList.Count - 1 do
begin
    Pd := PadList.Items[k]; N := PadNet.Items[k];
    nPad := nPad + 1;
    if (Pd.Net = nil) or (Pd.Net.Name <> N.Name) then
    begin
        PCBServer.SendMessageToRobots(Pd.I_ObjectAddress, c_Broadcast, PCBM_BeginModify, c_NoEventData);
        Pd.Net := N;
        PCBServer.SendMessageToRobots(Pd.I_ObjectAddress, c_Broadcast, PCBM_EndModify, c_NoEventData);
        nChg := nChg + 1;
    end;
end;
for k := 0 to Polys.Count - 1 do
begin
    Q := Polys.Items[k];
    Cnt := 0;
    for i := 0 to Lines.Count - 1 do
    begin
        F.DelimitedText := Lines[i];
        if (F.Count = 4) and (F[0] = 'G') and (F[1] = PolyNames[k]) then Cnt := Cnt + 1;
    end;
    if Cnt >= 3 then
    begin
        PCBServer.SendMessageToRobots(Q.I_ObjectAddress, c_Broadcast, PCBM_BeginModify, c_NoEventData);
        Seg := Q.Segments[0];
        Q.PointCount := Cnt;
        Seg.Kind := ePolySegmentLine;
        j := 0;
        for i := 0 to Lines.Count - 1 do
        begin
            F.DelimitedText := Lines[i];
            if (F.Count = 4) and (F[0] = 'G') and (F[1] = PolyNames[k]) then
            begin
                Seg.vx := OX + MM(ParseNum(F[2])); Seg.vy := OY + MM(ParseNum(F[3]));
                Q.Segments[j] := Seg;
                j := j + 1;
            end;
        end;
        PCBServer.SendMessageToRobots(Q.I_ObjectAddress, c_Broadcast, PCBM_EndModify, c_NoEventData);
        nP := nP + 1;
        ResultText := ResultText + PolyNames[k] + ' ' + IntToStr(Q.PointCount) + ' pts; ';
    end;
end;
PCBServer.PostProcess;
Names.Free; Objs.Free; Lines.Free; F.Free; PolyNames.Free; Polys.Free; PadList.Free; PadNet.Free;
SaveDoc('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
ResultText := ResultText + 'pads ' + IntToStr(nPad) + ', changed ' + IntToStr(nChg) + ', polygons ' + IntToStr(nP) + ', saved';
