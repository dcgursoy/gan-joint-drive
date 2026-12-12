// Phase 6 (D-072): schematic print clean-up, run after title_blocks.pas.
// Script body for the Altium MCP run_altium_script sandbox (helpers OpenSchDoc, SaveDoc, SandboxLog, List1).
//  - removes the read-only CrossRef parameters that Altium's automatic port cross-references hang on
//    ports (the project option AutoCrossReferences is set to 0 in GaN_Joint_Drive.PrjPcb, so they
//    are not regenerated; they ran off the sheet edge and over parts in the PDF);
//  - removes the template's Altium logo (it covered the project name) and its "property of Altium
//    Limited" text frame (wrong for this design);
//  - points PROJECT REVISION, DOCUMENT REVISION and REV at =Revision (the version-control special
//    strings print 40-character hashes that run over each other; =ItemRevision printed empty);
//  - sheet 1 notes: 74 mm board (MEC-1, D-026), 24-58 V operating range (PWR-1);
//  - sheet 02 title shortened to fit the title block.
var
    Doc, It, O : IDispatch;
    Kill : TInterfaceList;
    Sheets : TStringList;
    I, K, NRef, NImg, NFrame, NLab, NNote : Integer;
    Base, Rep, T : String;
begin
    Base := 'C:\Users\Public\Documents\Altium\GaN_Joint_Drive\';
    Sheets := List1;
    Sheets.Clear;
    Sheets.Add('GaN_Joint_Drive.SchDoc');
    Sheets.Add('01_Power_Stage.SchDoc');
    Sheets.Add('02_Current_Sensing.SchDoc');
    Sheets.Add('03_Controller.SchDoc');
    Sheets.Add('04_EtherCAT.SchDoc');
    Sheets.Add('05_Position_Sensing.SchDoc');
    Sheets.Add('06_Power_Protection.SchDoc');
    Rep := '';
    for K := 0 to Sheets.Count - 1 do
    begin
        SandboxLog('sheet ' + Sheets[K]);
        Doc := OpenSchDoc(Base + Sheets[K]);
        Kill := TInterfaceList.Create;
        NRef := 0; NImg := 0; NFrame := 0; NLab := 0; NNote := 0;
        SchServer.ProcessControl.PreProcess(Doc, '');
        It := Doc.SchIterator_Create;
        It.SetState_IterationDepth(eIterateAllLevels);
        It.AddFilter_ObjectSet(MkSet(eImage, eTextFrame, eLabel, eParameter));
        O := It.FirstSchObject;
        while O <> nil do
        begin
            if O.ObjectId = eImage then begin Kill.Add(O); NImg := NImg + 1; end
            else if O.ObjectId = eTextFrame then
            begin
                if Pos('ALTIUM LIMITED', UpperCase(O.Text)) > 0 then begin Kill.Add(O); NFrame := NFrame + 1; end;
            end
            else if O.ObjectId = eLabel then
            begin
                T := O.Text;
                if (T = '=VersionControl_ProjFolderRevNumber') or (T = '=VersionControl_RevNumber') or (T = '=ItemRevision') then
                begin
                    SchServer.RobotManager.SendMessage(O.I_ObjectAddress, c_BroadCast, SCHM_BeginModify, c_NoEventData);
                    O.Text := '=Revision';
                    SchServer.RobotManager.SendMessage(O.I_ObjectAddress, c_BroadCast, SCHM_EndModify, c_NoEventData);
                    NLab := NLab + 1;
                end;
                if (Pos('(60 V max)', T) > 0) or (Pos('68 mm round', T) > 0) then
                begin
                    T := StringReplace(T, '(60 V max)', '(24-58 V, survives 60 V)', 0);
                    T := StringReplace(T, '68 mm round', '74 mm round', 0);
                    SchServer.RobotManager.SendMessage(O.I_ObjectAddress, c_BroadCast, SCHM_BeginModify, c_NoEventData);
                    O.Text := T;
                    SchServer.RobotManager.SendMessage(O.I_ObjectAddress, c_BroadCast, SCHM_EndModify, c_NoEventData);
                    NNote := NNote + 1;
                end;
            end
            else if O.ObjectId = eParameter then
            begin
                if UpperCase(O.Name) = 'CROSSREF' then begin Kill.Add(O); NRef := NRef + 1; end
                else if (UpperCase(O.Name) = 'TITLE') and (O.Text = 'Current sensing and protection comparators') then
                begin
                    SchServer.RobotManager.SendMessage(O.I_ObjectAddress, c_BroadCast, SCHM_BeginModify, c_NoEventData);
                    O.Text := 'Current sensing and comparators';
                    SchServer.RobotManager.SendMessage(O.I_ObjectAddress, c_BroadCast, SCHM_EndModify, c_NoEventData);
                    NNote := NNote + 1;
                end;
            end;
            O := It.NextSchObject;
        end;
        Doc.SchIterator_Destroy(It);
        for I := 0 to Kill.Count - 1 do
        begin
            O := Kill.Items[I];
            O.Container.RemoveSchObject(O);
        end;
        SchServer.ProcessControl.PostProcess(Doc, '');
        Doc.GraphicallyInvalidate;
        SaveDoc(Base + Sheets[K]);
        Kill.Free;
        Rep := Rep + Sheets[K] + ': cross-refs ' + IntToStr(NRef) + ', images ' + IntToStr(NImg) + ', frames ' + IntToStr(NFrame) +
               ', rev labels ' + IntToStr(NLab) + ', notes/title ' + IntToStr(NNote) + #13#10;
    end;
    ResultText := Rep;
end;
