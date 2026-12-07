// DRC test coupon for the Phase 3 rules (2026-12-06).
// Script body for the Altium MCP run_altium_script sandbox. It places throwaway
// tracks on five nets so the DRC can be shown to catch what the rules are for
// and to pass what they must allow. Keep the run's snapshot id and roll the
// board back afterwards (rollback_altium_script): the coupon must never stay on
// the board.
//
// Procedure (order matters):
//   1. run this script (note the snapshot run_id);
//   2. close and reopen the PcbDoc (reload_document). Nets and tracks created by
//      script are judged on stale scope data until the board is reloaded: before
//      a reload the DRC flagged case 3c at 2 mm and a negated class query matched
//      ECAT tracks;
//   3. run_drc with Clearance, Width and Board Outline Clearance;
//   4. rollback_altium_script(run_id, discard_unsaved=True).
//
// Cases, coordinates in mm from the board origin (board = 34 mm radius circle):
//  1  L1  VBUS 1.0 wide at y=0, GND 0.6 wide at y=1.0: gap 0.20      FLAG  GJD_Clr_HV (0.25)
//  2  L1  GND at y=1.0, +3V3 0.3 wide at y=1.61: gap 0.16             PASS  default 0.15
//  3a L1  GND 0.3 at y=-3.275 to ECAT_IN_TX+ 0.15 at y=-5: gap 1.50   FLAG  GJD_Clr_ISO (2.0)
//  3b     same GND to ECAT_IN_TX- 0.15 at y=-5.35: gap 1.85           FLAG  GJD_Clr_ISO (2.0)
//  3c     ECAT_IN_TX+ to ECAT_IN_TX-: gap 0.20                        PASS  GJD_Clr_ISO_within (0.15)
//  4  L1  VBUS 1.0 wide (case 1 track)                                PASS  GJD_W_Power min 0.5
//  5  L1  GND 0.3 wide at y=33.55, x=-2..2: 0.24 from the edge        FLAG  GJD_Outline (0.5)
//  6  L1  VBUS 0.3 wide at y=8                                        FLAG  GJD_W_Power min 0.5
//  7  L3  VBUS 0.5 at y=-12, GND 0.3 at y=-11.4: gap 0.20             FLAG  GJD_Clr_HV (0.25)
//  8  L1  GND 0.3 wide at y=-33.25, x=-2..2: 0.54 from the edge       PASS  GJD_Outline (0.5)
// Result on 2026-12-06 after reload: exactly cases 1, 3a, 3b, 5, 6, 7 flagged
// (docs/drc/phase3_coupon_run.drc); the rest of the 34 violations are the
// coupon's own unrouted-net and net-antenna hits.

var
    Board : IDispatch;
    N1, N2, N3, N4, N5 : IDispatch;
    OX, OY : Integer;

function MkNet(Name : String) : IDispatch;
begin
    Result := PCBServer.PCBObjectFactory(eNetObject, eNoDimension, eCreate_Default);
    Result.Name := Name;
    Board.AddPCBObject(Result);
end;

procedure Trk(Net : IDispatch; X1, Y1, X2, Y2, W : Double; L : Integer);
var
    T : IDispatch;
begin
    T := PCBServer.PCBObjectFactory(eTrackObject, eNoDimension, eCreate_Default);
    T.X1 := OX + MM(X1);
    T.Y1 := OY + MM(Y1);
    T.X2 := OX + MM(X2);
    T.Y2 := OY + MM(Y2);
    T.Width := MM(W);
    T.Layer := L;
    T.Net := Net;
    Board.AddPCBObject(T);
    PCBServer.SendMessageToRobots(Board.I_ObjectAddress, c_Broadcast, PCBM_BoardRegisteration, T.I_ObjectAddress);
end;

Board := PCBServer.GetPCBBoardByPath('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
OX := Board.XOrigin;
OY := Board.YOrigin;
PCBServer.PreProcess;
N1 := MkNet('VBUS');
N2 := MkNet('GND');
N3 := MkNet('+3V3');
N4 := MkNet('ECAT_IN_TX+');
N5 := MkNet('ECAT_IN_TX-');
Trk(N1, -10, 0, 10, 0, 1.0, eTopLayer);            // 1, 4
Trk(N2, -10, 1.0, 10, 1.0, 0.6, eTopLayer);        // 1, 2
Trk(N3, -10, 1.61, 10, 1.61, 0.3, eTopLayer);      // 2
Trk(N4, -10, -5, 10, -5, 0.15, eTopLayer);         // 3
Trk(N2, -10, -3.275, 10, -3.275, 0.3, eTopLayer);  // 3
Trk(N5, -10, -5.35, 10, -5.35, 0.15, eTopLayer);   // 3
Trk(N2, -2, 33.55, 2, 33.55, 0.3, eTopLayer);      // 5
Trk(N1, -10, 8, 10, 8, 0.3, eTopLayer);            // 6
Trk(N1, -10, -12, 10, -12, 0.5, eMidLayer2);       // 7
Trk(N2, -10, -11.4, 10, -11.4, 0.3, eMidLayer2);   // 7
Trk(N2, -2, -33.25, 2, -33.25, 0.3, eTopLayer);    // 8
PCBServer.PostProcess;
SaveDoc('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
ResultText := 'coupon placed';
