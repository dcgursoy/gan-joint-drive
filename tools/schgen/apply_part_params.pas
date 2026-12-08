// Phase 6 (found in the 2026-12-08 audit): write each part's BOM data onto the schematic. The generator's
// set_parameter ops for Description, Manufacturer, Manufacturer Part Number and Fitted never reached the sheets in
// Phase 2 (only Value did). Reads tools/schgen/part_params.txt (sheet|designator|name|value, from build_sheets.py):
// Description goes to the component's own description (the BOM's Description column), the others become hidden
// parameters (updated in place when they exist). Script body for the Altium MCP run_altium_script sandbox.
var
    Doc, It, O, PIt, P, NP : IDispatch;
    Lines, F : TStringList;
    i, nDesc, nSet, nAdd, nMiss : Integer;
    Base, CurSheet, Des, Nm, Val : String;
    Found, Hit : Boolean;

Base := 'C:\Users\Public\Documents\Altium\GaN_Joint_Drive\';
Lines := TStringList.Create;
Lines.LoadFromFile(Base + 'tools\schgen\part_params.txt');
F := TStringList.Create;
F.Delimiter := '|';
F.StrictDelimiter := True;
nDesc := 0; nSet := 0; nAdd := 0; nMiss := 0;
CurSheet := '';
for i := 0 to Lines.Count - 1 do
begin
    F.DelimitedText := Lines[i];
    if F.Count = 4 then
    begin
        if F[0] <> CurSheet then
        begin
            if CurSheet <> '' then
            begin
                SchServer.ProcessControl.PostProcess(Doc, '');
                SaveDoc(Base + CurSheet);
            end;
            CurSheet := F[0];
            Doc := OpenSchDoc(Base + CurSheet);
            SchServer.ProcessControl.PreProcess(Doc, '');
        end;
        Des := F[1]; Nm := F[2]; Val := F[3];
        Hit := False;
        It := Doc.SchIterator_Create;
        It.AddFilter_ObjectSet(MkSet(eSchComponent));
        O := It.FirstSchObject;
        while O <> nil do
        begin
            if O.Designator.Text = Des then
            begin
                Hit := True;
                SchServer.RobotManager.SendMessage(O.I_ObjectAddress, c_BroadCast, SCHM_BeginModify, c_NoEventData);
                if Nm = 'Description' then
                begin
                    O.ComponentDescription := Val;
                    nDesc := nDesc + 1;
                end
                else
                begin
                    Found := False;
                    PIt := O.SchIterator_Create;
                    PIt.AddFilter_ObjectSet(MkSet(eParameter));
                    P := PIt.FirstSchObject;
                    while P <> nil do
                    begin
                        if P.Name = Nm then
                        begin
                            P.Text := Val;
                            Found := True;
                        end;
                        P := PIt.NextSchObject;
                    end;
                    O.SchIterator_Destroy(PIt);
                    if Found then nSet := nSet + 1
                    else
                    begin
                        NP := SchServer.SchObjectFactory(eParameter, eCreate_Default);
                        NP.Name := Nm;
                        NP.Text := Val;
                        NP.IsHidden := True;
                        NP.Location := O.Location;
                        O.AddSchObject(NP);
                        nAdd := nAdd + 1;
                    end;
                end;
                SchServer.RobotManager.SendMessage(O.I_ObjectAddress, c_BroadCast, SCHM_EndModify, c_NoEventData);
            end;
            O := It.NextSchObject;
        end;
        Doc.SchIterator_Destroy(It);
        if not Hit then nMiss := nMiss + 1;
    end;
end;
if CurSheet <> '' then
begin
    SchServer.ProcessControl.PostProcess(Doc, '');
    SaveDoc(Base + CurSheet);
end;
ResultText := IntToStr(Lines.Count) + ' lines: ' + IntToStr(nDesc) + ' descriptions, ' + IntToStr(nAdd) + ' parameters added, ' + IntToStr(nSet) + ' updated, ' + IntToStr(nMiss) + ' designators not found';
Lines.Free; F.Free;
