// Phase 6: fill the schematic title blocks. Sets (or adds) the hidden document parameters that the sheets'
// title-block special strings read, on all seven sheets. Script body for the Altium MCP run_altium_script sandbox.
var
    Doc, It, O, P : IDispatch;
    Sheets, Titles, Vals : TStringList;
    i, k, nSet, nAdd : Integer;
    Found : Boolean;
    Base, Nm : String;

procedure SetParam(Name, Value : String);
begin
    Found := False;
    It := Doc.SchIterator_Create;
    It.SetState_IterationDepth(eIterateFirstLevel);
    It.AddFilter_ObjectSet(MkSet(eParameter));
    O := It.FirstSchObject;
    while O <> nil do
    begin
        if UpperCase(O.Name) = UpperCase(Name) then
        begin
            SchServer.RobotManager.SendMessage(O.I_ObjectAddress, c_BroadCast, SCHM_BeginModify, c_NoEventData);
            O.Text := Value;
            SchServer.RobotManager.SendMessage(O.I_ObjectAddress, c_BroadCast, SCHM_EndModify, c_NoEventData);
            Found := True;
            nSet := nSet + 1;
        end;
        O := It.NextSchObject;
    end;
    Doc.SchIterator_Destroy(It);
    if not Found then
    begin
        P := SchServer.SchObjectFactory(eParameter, eCreate_Default);
        P.Name := Name;
        P.Text := Value;
        P.IsHidden := True;
        Doc.AddSchObject(P);
        SchServer.RobotManager.SendMessage(Doc.I_ObjectAddress, c_BroadCast, SCHM_PrimitiveRegistration, P.I_ObjectAddress);
        nAdd := nAdd + 1;
    end;
end;

Base := 'C:\Users\Public\Documents\Altium\GaN_Joint_Drive\';
Sheets := TStringList.Create; Titles := TStringList.Create; Vals := TStringList.Create;
Sheets.Add('GaN_Joint_Drive.SchDoc');     Titles.Add('GaN Joint Drive - top level');
Sheets.Add('01_Power_Stage.SchDoc');      Titles.Add('Power stage');
Sheets.Add('02_Current_Sensing.SchDoc');  Titles.Add('Current sensing and protection comparators');
Sheets.Add('03_Controller.SchDoc');       Titles.Add('Controller (STM32G474)');
Sheets.Add('04_EtherCAT.SchDoc');         Titles.Add('EtherCAT slave (LAN9252)');
Sheets.Add('05_Position_Sensing.SchDoc'); Titles.Add('Position sensing (AS5047U)');
Sheets.Add('06_Power_Protection.SchDoc'); Titles.Add('Input protection and supplies');
Vals.Add('Project=GaN Joint Drive');
Vals.Add('Item=GJD-PCBA');
Vals.Add('ItemRevision=A');
Vals.Add('Revision=A');
Vals.Add('DrawnBy=D. Gursoy');
Vals.Add('Engineer=D. Gursoy');
Vals.Add('Author=D. Gursoy');
Vals.Add('CheckedBy=-');
Vals.Add('ApprovedBy=-');
Vals.Add('CompanyName=-');
Vals.Add('Organization=-');
Vals.Add('Address1= ');
Vals.Add('Address2= ');
Vals.Add('Address3= ');
Vals.Add('Address4= ');
Vals.Add('DocumentNumber=GJD-SCH-A');
Vals.Add('DOC_NO_SCH_DWG=GJD-SCH-A');
Vals.Add('PCB_DWG_NO=GJD-PCB-A');
Vals.Add('DOC_NO_FAB_DWG=GJD-FAB-A');
Vals.Add('DOC_NO_ASSY_DWG=GJD-ASY-A');
Vals.Add('DOC_NO_BOM=GJD-BOM-A');
Vals.Add('CAGE_CODE=-');
Vals.Add('SCH_SCALE=NONE');
Vals.Add('DSN_APP_DATE=2026-12-07');
Vals.Add('CHK_APP_DATE=-');
Vals.Add('ENG_APP_DATE=-');
nSet := 0; nAdd := 0;
for i := 0 to Sheets.Count - 1 do
begin
    Doc := OpenSchDoc(Base + Sheets[i]);
    SchServer.ProcessControl.PreProcess(Doc, '');
    SetParam('Title', Titles[i]);
    for k := 0 to Vals.Count - 1 do
        SetParam(Vals.Names[k], Vals.ValueFromIndex[k]);
    SchServer.ProcessControl.PostProcess(Doc, '');
    SaveDoc(Base + Sheets[i]);
end;
ResultText := IntToStr(Sheets.Count) + ' sheets, ' + IntToStr(nSet) + ' parameters set, ' + IntToStr(nAdd) + ' added';
Sheets.Free; Titles.Free; Vals.Free;
