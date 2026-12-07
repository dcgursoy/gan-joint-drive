// DRC pad coupon for the EtherCAT barrier pad rules (Phase 3, 2026-12-06).
// Same procedure as drc_coupon.pas: run, note the snapshot run_id, reload the
// PcbDoc, run_drc (Clearance), roll back.
//
// Free pads on L1, 0.6 x 0.6 mm, coordinates in mm from the board origin:
//  P1 ECAT_IN_TX+ at (0, 0)
//  P2 GND        at (1.6, 0):  edge gap 1.0 to P1   FLAG  GJD_Clr_ISO_pads (2.0)
//  P3 ECAT_IN_TX- at (0, -0.9): edge gap 0.3 to P1  PASS  GJD_Clr_ISO_within (0.15)
//  P4 GND        at (0, 3.0):  edge gap 2.4 to P1   PASS
//  P2 to P3 diagonal: edge gap 1.24              FLAG  GJD_Clr_ISO_pads (2.0)
// Result on 2026-12-06 after reload: P1-P2 and P2-P3 flagged, nothing else
// (docs/drc/phase3_pad_coupon_run.drc; the third entry is the coupon's own
// unrouted GND).
// The GJD_Clr_ISO_part_* exemptions need real components (InComponent), so they
// are tested in Phase 4 once the footprints are on the board.

var
    Board : IDispatch;
    NP, NN, NG : IDispatch;
    OX, OY : Integer;

function MkNet(Name : String) : IDispatch;
begin
    Result := PCBServer.PCBObjectFactory(eNetObject, eNoDimension, eCreate_Default);
    Result.Name := Name;
    Board.AddPCBObject(Result);
end;

procedure SmdPad(Nm : String; Net : IDispatch; X, Y : Double);
var
    P : IDispatch;
begin
    P := PCBServer.PCBObjectFactory(ePadObject, eNoDimension, eCreate_Default);
    P.X := OX + MM(X);
    P.Y := OY + MM(Y);
    P.Layer := eTopLayer;
    P.HoleSize := 0;
    P.TopXSize := MM(0.6);
    P.TopYSize := MM(0.6);
    P.Name := Nm;
    P.Net := Net;
    Board.AddPCBObject(P);
    PCBServer.SendMessageToRobots(Board.I_ObjectAddress, c_Broadcast, PCBM_BoardRegisteration, P.I_ObjectAddress);
end;

Board := PCBServer.GetPCBBoardByPath('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
OX := Board.XOrigin;
OY := Board.YOrigin;
PCBServer.PreProcess;
NP := MkNet('ECAT_IN_TX+');
NN := MkNet('ECAT_IN_TX-');
NG := MkNet('GND');
SmdPad('P1', NP, 0, 0);
SmdPad('P2', NG, 1.6, 0);
SmdPad('P3', NN, 0, -0.9);
SmdPad('P4', NG, 0, 3.0);
PCBServer.PostProcess;
SaveDoc('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
ResultText := 'pad coupon placed';
