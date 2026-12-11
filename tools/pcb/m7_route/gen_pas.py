"""Turn a planned-copper list (strip_plan.PLAN) into one DelphiScript body for run_altium_script."""
LAY = {"L1": "eTopLayer", "L3": "eMidLayer2", "L5": "eMidLayer4", "L6": "eBottomLayer"}

HEAD = r"""var
    Board, It, O, T, V : IDispatch;
    OX, OY, nT, nV, nD, nR, nC : Integer;
    NetNames : TStringList;
    NetObjs : TInterfaceList;

function NetOf(Name : String) : IDispatch;
var k : Integer;
begin
    Result := nil;
    k := NetNames.IndexOf(Name);
    if k >= 0 then Result := NetObjs.Items[k];
end;

procedure Trk(N : String; X1, Y1, X2, Y2, W : Double; L : Integer);
begin
    T := PCBServer.PCBObjectFactory(eTrackObject, eNoDimension, eCreate_Default);
    T.X1 := OX + MM(X1); T.Y1 := OY + MM(Y1); T.X2 := OX + MM(X2); T.Y2 := OY + MM(Y2);
    T.Width := MM(W); T.Layer := L; T.Net := NetOf(N);
    Board.AddPCBObject(T);
    PCBServer.SendMessageToRobots(Board.I_ObjectAddress, c_Broadcast, PCBM_BoardRegisteration, T.I_ObjectAddress);
    nT := nT + 1;
end;

procedure DelIn(N : String; L : Integer; X1, Y1, X2, Y2 : Double);
var It2, O2 : IDispatch; Lst : TInterfaceList; k : Integer;
begin
    Lst := TInterfaceList.Create;
    It2 := Board.BoardIterator_Create;
    It2.AddFilter_ObjectSet(MkSet(eTrackObject));
    It2.AddFilter_LayerSet(MkSet(L));
    It2.AddFilter_Method(eProcessAll);
    O2 := It2.FirstPCBObject;
    while O2 <> nil do
    begin
        if O2.Net <> nil then
            if (O2.Net.Name = N) and (O2.X1 >= OX + MM(X1)) and (O2.X1 <= OX + MM(X2)) and (O2.X2 >= OX + MM(X1)) and (O2.X2 <= OX + MM(X2))
               and (O2.Y1 >= OY + MM(Y1)) and (O2.Y1 <= OY + MM(Y2)) and (O2.Y2 >= OY + MM(Y1)) and (O2.Y2 <= OY + MM(Y2)) then
                Lst.Add(O2);
        O2 := It2.NextPCBObject;
    end;
    Board.BoardIterator_Destroy(It2);
    for k := 0 to Lst.Count - 1 do
        Board.RemovePCBObject(Lst.Items[k]);
    nD := nD + Lst.Count;
    Lst.Free;
end;

procedure DelViaAt(N : String; X, Y : Double);
var It2, O2 : IDispatch; Lst : TInterfaceList; k : Integer;
begin
    Lst := TInterfaceList.Create;
    It2 := Board.BoardIterator_Create;
    It2.AddFilter_ObjectSet(MkSet(eViaObject));
    It2.AddFilter_LayerSet(AllLayers);
    It2.AddFilter_Method(eProcessAll);
    O2 := It2.FirstPCBObject;
    while O2 <> nil do
    begin
        if O2.Net <> nil then
            if (O2.Net.Name = N) and (Abs(O2.X - (OX + MM(X))) < MM(0.01)) and (Abs(O2.Y - (OY + MM(Y))) < MM(0.01)) then
                Lst.Add(O2);
        O2 := It2.NextPCBObject;
    end;
    Board.BoardIterator_Destroy(It2);
    for k := 0 to Lst.Count - 1 do
        Board.RemovePCBObject(Lst.Items[k]);
    nD := nD + Lst.Count;
    Lst.Free;
end;

procedure Renet(NF, NTo : String; X1, Y1, X2, Y2 : Double);
var It2, O2 : IDispatch; Lst : TInterfaceList; k : Integer; Inb : Boolean;
begin
    Lst := TInterfaceList.Create;
    It2 := Board.BoardIterator_Create;
    It2.AddFilter_ObjectSet(MkSet(eTrackObject, eViaObject));
    It2.AddFilter_LayerSet(AllLayers);
    It2.AddFilter_Method(eProcessAll);
    O2 := It2.FirstPCBObject;
    while O2 <> nil do
    begin
        if O2.Net <> nil then
            if O2.Net.Name = NF then
            begin
                if O2.ObjectId = eViaObject then
                    Inb := (O2.X >= OX + MM(X1)) and (O2.X <= OX + MM(X2)) and (O2.Y >= OY + MM(Y1)) and (O2.Y <= OY + MM(Y2))
                else
                    Inb := (O2.X1 >= OX + MM(X1)) and (O2.X1 <= OX + MM(X2)) and (O2.X2 >= OX + MM(X1)) and (O2.X2 <= OX + MM(X2))
                       and (O2.Y1 >= OY + MM(Y1)) and (O2.Y1 <= OY + MM(Y2)) and (O2.Y2 >= OY + MM(Y1)) and (O2.Y2 <= OY + MM(Y2));
                if Inb then Lst.Add(O2);
            end;
        O2 := It2.NextPCBObject;
    end;
    Board.BoardIterator_Destroy(It2);
    for k := 0 to Lst.Count - 1 do
    begin
        O2 := Lst.Items[k];
        O2.BeginModify;
        O2.Net := NetOf(NTo);
        O2.EndModify;
    end;
    nR := nR + Lst.Count;
    Lst.Free;
end;

procedure TurnComp(Ref : String; X, Y, R : Double);
var It2, C2 : IDispatch;
begin
    It2 := Board.BoardIterator_Create;
    It2.AddFilter_ObjectSet(MkSet(eComponentObject));
    It2.AddFilter_LayerSet(AllLayers);
    It2.AddFilter_Method(eProcessAll);
    C2 := It2.FirstPCBObject;
    while C2 <> nil do
    begin
        if C2.Name.Text = Ref then
        begin
            PCBServer.SendMessageToRobots(C2.I_ObjectAddress, c_Broadcast, PCBM_BeginModify, c_NoEventData);
            C2.Rotation := R;
            C2.MoveToXY(OX + MM(X), OY + MM(Y));
            PCBServer.SendMessageToRobots(C2.I_ObjectAddress, c_Broadcast, PCBM_EndModify, c_NoEventData);
            nC := nC + 1;
        end;
        C2 := It2.NextPCBObject;
    end;
    Board.BoardIterator_Destroy(It2);
end;

procedure Via(N : String; X, Y, D, H : Double);
begin
    V := PCBServer.PCBObjectFactory(eViaObject, eNoDimension, eCreate_Default);
    V.X := OX + MM(X); V.Y := OY + MM(Y); V.Size := MM(D); V.HoleSize := MM(H);
    V.LowLayer := eTopLayer; V.HighLayer := eBottomLayer; V.Net := NetOf(N);
    Board.AddPCBObject(V);
    PCBServer.SendMessageToRobots(Board.I_ObjectAddress, c_Broadcast, PCBM_BoardRegisteration, V.I_ObjectAddress);
    nV := nV + 1;
end;

Board := PCBServer.GetPCBBoardByPath('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
OX := Board.XOrigin; OY := Board.YOrigin; nT := 0; nV := 0; nD := 0; nR := 0; nC := 0;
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
S1 := '';
"""


def fmt(v):
    return f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def generate(plan, path, deletes=(), renets=(), moves=(), delvias=()):
    nets = sorted({p[1] for p in plan})
    out = [HEAD]
    for n in nets:
        out.append(f"if NetNames.IndexOf('{n}') < 0 then S1 := S1 + '{n} ';")
    out += ["if S1 <> '' then", "begin", "    ResultText := 'missing nets: ' + S1;", "    NetNames.Free; NetObjs.Free;", "    Exit;", "end;",
            "PCBServer.PreProcess;"]
    for ref, x, y, rot in moves:
        out.append(f"TurnComp('{ref}', {x}, {y}, {rot});")
    for n, lay, (x1, y1, x2, y2) in deletes:
        out.append(f"DelIn('{n}', {LAY[lay]}, {x1}, {y1}, {x2}, {y2});")
    for n, x, y in delvias:
        out.append(f"DelViaAt('{n}', {x}, {y});")
    for nf, nt_, (x1, y1, x2, y2) in renets:
        out.append(f"Renet('{nf}', '{nt_}', {x1}, {y1}, {x2}, {y2});")
    nt = nv = 0
    for p in plan:
        if p[0] == "via":
            _, n, x, y, d, h = p
            out.append(f"Via('{n}', {fmt(float(x))}, {fmt(float(y))}, {fmt(float(d))}, {fmt(float(h))});")
            nv += 1
        else:
            _, n, lay, pts, w = p
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                if abs(xa - xb) < 1e-9 and abs(ya - yb) < 1e-9:
                    continue
                out.append(f"Trk('{n}', {fmt(float(xa))}, {fmt(float(ya))}, {fmt(float(xb))}, {fmt(float(yb))}, {fmt(float(w))}, {LAY[lay]});")
                nt += 1
    out += ["PCBServer.PostProcess;", "Board.ViewManager_FullUpdate;", "NetNames.Free; NetObjs.Free;",
            "ResultText := 'parts ' + IntToStr(nC) + ', renet ' + IntToStr(nR) + ', deleted ' + IntToStr(nD) + ', tracks ' + IntToStr(nT) + ', vias ' + IntToStr(nV);"]
    open(path, "w", encoding="utf-8").write("\n".join(out))
    return nt, nv
