// Board-level features of GaN_Joint_Drive.PcbDoc that are not components (Phase 4, D-027).
// Script body for the Altium MCP run_altium_script sandbox; safe to run again: each part
// first removes what it made before.
//   1. Differential pairs (names = the members of the ECAT_100R and KELVIN diff-pair classes
//      in tools/pcb/rules.py), so the 100 ohm and Kelvin pair rules have objects to act on.
//   2. Mounting holes MH1..MH3: free non-plated pads (2.7 mm, M2.5 medium clearance) with a
//      6 mm copper keep-out on every layer, 120 deg apart at r = 34 mm (Q-013). Free pads, not
//      components, so an Update PCB never proposes to delete them.
//   3. EtherCAT cable-side voids (D-022): keep-out regions on L2..L6 over each cable-side zone
//      (x 2.6..17.6 mm, y 19.8..36.5 mm and its mirror), notched around the Bob-Smith caps'
//      slots (C426/C428 at x = +-2.4, y = 27.0: slot x 1.9..2.9, y 25.9..28.1) so the
//      non-plated slot is not inside a keep-out. No plane, pour, track or via can sit under the cable-side copper.
//   4. A top-layer keep-out under the L603 coil (Murata), taken from the placed pads.

var
    Board, It, O, DP, NP, NN, P, Rg, C : IDispatch;
    Pairs, Have : TStringList;
    Victims : TInterfaceList;
    i, k, L, Z, p1, OX, OY, nDP, nMH, nKO, Ka, Kb, Kc, Kd : Integer;
    G1, G2 : TCoordRect;
    LC : IPCB_Component;
    PA, PB, PX : IPCB_Pad;
    Nm, V : String;
    HX, HY : array[0..2] of Double;
    Layers : array[0..4] of Integer;
    A, Rk, S : Double;

function FindNet(Name : String) : IDispatch;
var
    It2, O2 : IDispatch;
begin
    Result := nil;
    It2 := Board.BoardIterator_Create;
    It2.AddFilter_ObjectSet(MkSet(eNetObject));
    It2.AddFilter_LayerSet(AllLayers);
    It2.AddFilter_Method(eProcessAll);
    O2 := It2.FirstPCBObject;
    while O2 <> nil do
    begin
        if O2.Name = Name then Result := O2;
        O2 := It2.NextPCBObject;
    end;
    Board.BoardIterator_Destroy(It2);
end;

procedure Pt(X, Y : Double);
begin
    C.AddPoint(OX + MM(X), OY + MM(Y));
end;

procedure Reg(Obj : IDispatch);
begin
    Board.AddPCBObject(Obj);
    PCBServer.SendMessageToRobots(Board.I_ObjectAddress, c_Broadcast, PCBM_BoardRegisteration, Obj.I_ObjectAddress);
end;

Board := PCBServer.GetPCBBoardByPath('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
OX := Board.XOrigin;
OY := Board.YOrigin;
PCBServer.PreProcess;

// ---- remove what an earlier run made: diff pairs, MH pads, keep-out regions
Victims := TInterfaceList.Create;
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eDifferentialPairObject, ePadObject, eRegionObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
O := It.FirstPCBObject;
while O <> nil do
begin
    if O.ObjectId = eDifferentialPairObject then Victims.Add(O)
    else if (O.ObjectId = ePadObject) and (O.Component = nil) and (Copy(O.Name, 1, 2) = 'MH') then Victims.Add(O)
    else if (O.ObjectId = eRegionObject) and (O.Component = nil) and ((O.Layer = eKeepOutLayer) or O.IsKeepout) then Victims.Add(O);
    O := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
for i := 0 to Victims.Count - 1 do
    Board.RemovePCBObject(Victims.Items[i]);
Victims.Free;

// ---- 1. differential pairs
Pairs := TStringList.Create;
Pairs.Add('PA_TX=TXPA|TXNA'); Pairs.Add('PA_RX=RXPA|RXNA'); Pairs.Add('PB_TX=TXPB|TXNB'); Pairs.Add('PB_RX=RXPB|RXNB');
Pairs.Add('PA_TX_CM=TXA_CP|TXA_CN'); Pairs.Add('PA_RX_CM=RXA_CP|RXA_CN'); Pairs.Add('PB_TX_CM=TXB_CP|TXB_CN'); Pairs.Add('PB_RX_CM=RXB_CP|RXB_CN');
Pairs.Add('IN_TX=ECAT_IN_TX+|ECAT_IN_TX-'); Pairs.Add('IN_RX=ECAT_IN_RX+|ECAT_IN_RX-'); Pairs.Add('OUT_TX=ECAT_OUT_TX+|ECAT_OUT_TX-'); Pairs.Add('OUT_RX=ECAT_OUT_RX+|ECAT_OUT_RX-');
Pairs.Add('KS_U=ISNS_U_P|ISNS_U_N'); Pairs.Add('KS_V=ISNS_V_P|ISNS_V_N'); Pairs.Add('KS_W=ISNS_W_P|ISNS_W_N'); Pairs.Add('KS_BUS=ISNS_BUS_P|ISNS_BUS_N');
nDP := 0;
for i := 0 to Pairs.Count - 1 do
begin
    V := Pairs.ValueFromIndex[i];
    p1 := Pos('|', V);
    NP := FindNet(Copy(V, 1, p1 - 1));
    NN := FindNet(Copy(V, p1 + 1, 99));
    if (NP <> nil) and (NN <> nil) then
    begin
        DP := PCBServer.PCBObjectFactory(eDifferentialPairObject, eNoDimension, eCreate_Default);
        DP.Name := Pairs.Names[i];
        DP.PositiveNet := NP;
        DP.NegativeNet := NN;
        Reg(DP);
        nDP := nDP + 1;
    end;
end;
Pairs.Free;

// ---- 2. mounting holes
HX[0] := 0.0;      HY[0] := 34.0;
HX[1] := -29.445;  HY[1] := -17.0;
HX[2] := 29.445;   HY[2] := -17.0;
nMH := 0;
for i := 0 to 2 do
begin
    P := PCBServer.PCBObjectFactory(ePadObject, eNoDimension, eCreate_Default);
    P.X := OX + MM(HX[i]);
    P.Y := OY + MM(HY[i]);
    P.Layer := eMultiLayer;
    P.Plated := False;
    P.HoleSize := MM(2.7);
    P.TopXSize := MM(2.7); P.TopYSize := MM(2.7);
    P.MidXSize := MM(2.7); P.MidYSize := MM(2.7);
    P.BotXSize := MM(2.7); P.BotYSize := MM(2.7);
    P.TopShape := eRounded;
    P.Name := 'MH' + IntToStr(i + 1);
    Reg(P);
    C := PCBServer.PCBContourFactory;
    Rk := 3.0 / Cos(Pi / 32);
    for k := 0 to 31 do
    begin
        A := 2 * Pi * k / 32;
        Pt(HX[i] + Rk * Cos(A), HY[i] + Rk * Sin(A));
    end;
    Rg := PCBServer.PCBObjectFactory(eRegionObject, eNoDimension, eCreate_Default);
    Rg.Layer := eKeepOutLayer;
    Rg.SetOutlineContour(C);
    Reg(Rg);
    nMH := nMH + 1;
end;

// ---- 3. cable-side voids on L2..L6
Layers[0] := eMidLayer1; Layers[1] := eMidLayer2; Layers[2] := eMidLayer3; Layers[3] := eMidLayer4; Layers[4] := eBottomLayer;
nKO := 0;
for Z := 0 to 1 do
begin
    if Z = 0 then S := 1.0 else S := -1.0;
    for L := 0 to 4 do
    begin
        C := PCBServer.PCBContourFactory;
        Pt(S * 2.6, 19.8); Pt(S * 17.6, 19.8); Pt(S * 17.6, 36.5); Pt(S * 2.6, 36.5);
        Pt(S * 2.6, 28.4); Pt(S * 3.2, 28.4); Pt(S * 3.2, 25.6); Pt(S * 2.6, 25.6);
        Rg := PCBServer.PCBObjectFactory(eRegionObject, eNoDimension, eCreate_Default);
        Rg.Layer := Layers[L];
        Rg.IsKeepout := True;
        Rg.SetOutlineContour(C);
        Reg(Rg);
        nKO := nKO + 1;
    end;
end;
// ---- 4. L603 (Murata DFE201610E): no copper under the coil between its pads (Murata). The
// keep-out is taken from the placed part's two pads, so it follows the part: it spans the
// pads' width and fills the gap between them, 0.17 mm from each pad (0.15 exactly rounds
// under the rule).
C := PCBServer.PCBContourFactory;
LC := Board.GetPcbComponentByRefDes('L603');
if LC <> nil then
begin
    It := LC.GroupIterator_Create;
    It.AddFilter_ObjectSet(MkSet(ePadObject));
    PX := It.FirstPCBObject;
    PA := nil; PB := nil;
    while PX <> nil do
    begin
        if PA = nil then PA := PX else PB := PX;
        PX := It.NextPCBObject;
    end;
    LC.GroupIterator_Destroy(It);
    if Abs(PA.Y - PB.Y) > Abs(PA.X - PB.X) then
    begin
        // pads one above the other: G1 = the lower pad
        if PA.Y < PB.Y then begin G1 := PA.BoundingRectangle; G2 := PB.BoundingRectangle; end
        else begin G1 := PB.BoundingRectangle; G2 := PA.BoundingRectangle; end;
        Ka := Min(G1.Left, G2.Left); Kb := G1.Top + MM(0.17); Kc := Max(G1.Right, G2.Right); Kd := G2.Bottom - MM(0.17);
    end
    else
    begin
        // pads side by side: G1 = the left pad
        if PA.X < PB.X then begin G1 := PA.BoundingRectangle; G2 := PB.BoundingRectangle; end
        else begin G1 := PB.BoundingRectangle; G2 := PA.BoundingRectangle; end;
        Ka := G1.Right + MM(0.17); Kb := Min(G1.Bottom, G2.Bottom); Kc := G2.Left - MM(0.17); Kd := Max(G1.Top, G2.Top);
    end;
    C.AddPoint(Ka, Kb); C.AddPoint(Kc, Kb); C.AddPoint(Kc, Kd); C.AddPoint(Ka, Kd);
    Rg := PCBServer.PCBObjectFactory(eRegionObject, eNoDimension, eCreate_Default);
    Rg.Layer := eTopLayer;
    Rg.IsKeepout := True;
    Rg.SetOutlineContour(C);
    Reg(Rg);
    nKO := nKO + 1;
end;
PCBServer.PostProcess;
SaveDoc('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
ResultText := IntToStr(nDP) + ' diff pairs, ' + IntToStr(nMH) + ' mounting holes, ' + IntToStr(nKO) + ' keep-outs (10 cable-side + L603)';
