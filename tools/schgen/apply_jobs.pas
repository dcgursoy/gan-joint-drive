// Redraws schematic sheets from records files written by ops_to_lines.py.
// Body for the Altium MCP run_altium_script sandbox. Reads
// C:\Users\Public\altium_mcp\jobs.txt: one 'sheet_path|records_path' per line.
// Each sheet: clear components/wires/labels/ports/power ports/junctions/no-ERC
// and our own notes (the title block stays), apply the records, save. One undo group per sheet.
var
    Doc, LibDoc, Iter, Prim, Found, Rep, Obj, Param, Last, Sym, Ent : IDispatch;
    Lines, Jobs : TStringList;
    Victims : TInterfaceList;
    i, j, Placed, Gfx, Errs : Integer;
    Rec, Kind, CurLib, Err, Summary : String;
    NoteColor : Integer;
    PendingSym : Boolean;

function Fld(S : String; Idx : Integer) : String;
var
    p, c : Integer;
begin
    for c := 1 to Idx do
    begin
        p := Pos('|', S);
        if p = 0 then
        begin
            Result := '';
            Exit;
        end;
        S := Copy(S, p + 1, Length(S));
    end;
    p := Pos('|', S);
    if p = 0 then Result := S else Result := Copy(S, 1, p - 1);
end;

function Mil(S : String) : Integer;
begin
    Result := MilsToCoord(StrToInt(S));
end;

function Replicate(Comp : IDispatch) : IDispatch;
var
    It, O : IDispatch;
    Have, Want : Integer;
begin
    Result := Comp.Replicate;
    Want := 0;
    It := Comp.SchIterator_Create;
    O := It.FirstSchObject;
    while O <> nil do
    begin
        Want := Want + 1;
        O := It.NextSchObject;
    end;
    Comp.SchIterator_Destroy(It);
    Have := 0;
    It := Result.SchIterator_Create;
    O := It.FirstSchObject;
    while O <> nil do
    begin
        Have := Have + 1;
        O := It.NextSchObject;
    end;
    Result.SchIterator_Destroy(It);
    if Have >= Want then Exit;
    It := Comp.SchIterator_Create;
    O := It.FirstSchObject;
    while O <> nil do
    begin
        if (O.Container <> nil) and (O.Container.ObjectId <> eSchComponent) then
            Result.AddSchObject(O.Replicate);
        O := It.NextSchObject;
    end;
    Comp.SchIterator_Destroy(It);
end;

procedure Reg(O : IDispatch);
begin
    Doc.RegisterSchObjectInContainer(O);
    SchServer.RobotManager.SendMessage(Doc.I_ObjectAddress, c_BroadCast, SCHM_PrimitiveRegistration, O.I_ObjectAddress);
end;

procedure FlushSym;
begin
    // a sheet symbol is registered only after all its entries are attached, so the
    // document (and the compiler) sees the entries as part of the symbol
    Reg(Sym);
    PendingSym := False;
end;

procedure ApplySheet(SheetPath : String; LinesPath : String);
begin
    PendingSym := False;
    SandboxLog('open ' + SheetPath);
    Doc := OpenSchDoc(SheetPath);
    SchServer.ProcessControl.PreProcess(Doc, '');
    Victims := TInterfaceList.Create;
    Iter := Doc.SchIterator_Create;
    Iter.AddFilter_ObjectSet(MkSet(eSchComponent, eWire, eNetLabel, ePort, ePowerObject, eNoERC, eJunction, eSheetSymbol, eLabel));
    Obj := Iter.FirstSchObject;
    while Obj <> nil do
    begin
        // text labels: only our own notes (NoteColor), never the title block's
        if (Obj.ObjectId <> eLabel) or (Obj.Color = NoteColor) then
            Victims.Add(Obj);
        Obj := Iter.NextSchObject;
    end;
    Doc.SchIterator_Destroy(Iter);
    for i := 0 to Victims.Count - 1 do
    begin
        Obj := Victims.Items[i];
        Doc.RemoveSchObject(Obj);
        SchServer.RobotManager.SendMessage(Doc.I_ObjectAddress, c_BroadCast, SCHM_PrimitiveRegistration, Obj.I_ObjectAddress);
    end;
    Victims.Free;
    SandboxLog('apply ' + LinesPath);
    Lines := TStringList.Create;
    Lines.LoadFromFile(LinesPath);
    CurLib := '';
    Placed := 0;
    Gfx := 0;
    Errs := 0;
    Err := '';
    Last := nil;
    for i := 0 to Lines.Count - 1 do
    begin
        Rec := Lines[i];
        Kind := Fld(Rec, 0);
        if (Kind <> 'E') and PendingSym then FlushSym;
        if Kind = 'P' then
        begin
            if Fld(Rec, 2) <> CurLib then
            begin
                CurLib := Fld(Rec, 2);
                LibDoc := SchServer.GetSchDocumentByPath(CurLib);
                if LibDoc = nil then
                begin
                    Client.OpenDocument('SCHLIB', CurLib);
                    LibDoc := SchServer.GetSchDocumentByPath(CurLib);
                end;
            end;
            Found := nil;
            Iter := LibDoc.SchLibIterator_Create;
            Iter.AddFilter_ObjectSet(MkSet(eSchComponent));
            Prim := Iter.FirstSchObject;
            while Prim <> nil do
            begin
                if Prim.LibReference = Fld(Rec, 3) then Found := Prim;
                Prim := Iter.NextSchObject;
            end;
            LibDoc.SchIterator_Destroy(Iter);
            if Found = nil then
            begin
                Errs := Errs + 1;
                Err := Err + 'missing ' + Fld(Rec, 3) + '; ';
                Last := nil;
            end
            else
            begin
                Rep := Replicate(Found);
                Rep.Designator.Text := Fld(Rec, 1);
                Rep.LibraryPath := CurLib;
                Rep.SourceLibraryName := ExtractFileName(CurLib);
                Rep.Orientation := StrToInt(Fld(Rec, 6));
                Reg(Rep);
                Rep.MoveByXY(Mil(Fld(Rec, 4)) - Rep.Location.X, Mil(Fld(Rec, 5)) - Rep.Location.Y);
                if Fld(Rec, 7) <> '' then Rep.Comment.Text := Fld(Rec, 7);
                Last := Rep;
                Placed := Placed + 1;
            end;
        end
        else if Kind = 'A' then
        begin
            Param := nil;
            if Last <> nil then
            begin
                Iter := Last.SchIterator_Create;
                Iter.AddFilter_ObjectSet(MkSet(eParameter));
                Prim := Iter.FirstSchObject;
                while Prim <> nil do
                begin
                    if Prim.Name = Fld(Rec, 1) then Param := Prim;
                    Prim := Iter.NextSchObject;
                end;
                Last.SchIterator_Destroy(Iter);
                if Param <> nil then
                    Param.Text := Fld(Rec, 2)
                else
                begin
                    Param := SchServer.SchObjectFactory(eParameter, eCreate_Default);
                    Param.Name := Fld(Rec, 1);
                    Param.Text := Fld(Rec, 2);
                    Param.IsHidden := True;
                    Param.Location := Last.Location;
                    Last.AddSchObject(Param);
                    SchServer.RobotManager.SendMessage(Last.I_ObjectAddress, c_BroadCast, SCHM_PrimitiveRegistration, Param.I_ObjectAddress);
                end;
            end;
        end
        else if Kind = 'W' then
        begin
            Obj := SchServer.SchObjectFactory(eWire, eCreate_GlobalCopy);
            Obj.Location := Point(Mil(Fld(Rec, 1)), Mil(Fld(Rec, 2)));
            Obj.InsertVertex := 1;
            Obj.SetState_Vertex(1, Point(Mil(Fld(Rec, 1)), Mil(Fld(Rec, 2))));
            Obj.InsertVertex := 2;
            Obj.SetState_Vertex(2, Point(Mil(Fld(Rec, 3)), Mil(Fld(Rec, 4))));
            Reg(Obj);
            Gfx := Gfx + 1;
        end
        else if Kind = 'L' then
        begin
            Obj := SchServer.SchObjectFactory(eNetLabel, eCreate_GlobalCopy);
            Obj.Location := Point(Mil(Fld(Rec, 1)), Mil(Fld(Rec, 2)));
            Obj.Orientation := StrToInt(Fld(Rec, 3));
            Obj.Justification := StrToInt(Fld(Rec, 4));
            Obj.Text := Fld(Rec, 5);
            Reg(Obj);
            Gfx := Gfx + 1;
        end
        else if Kind = 'G' then
        begin
            Obj := SchServer.SchObjectFactory(ePowerObject, eCreate_GlobalCopy);
            Obj.Location := Point(Mil(Fld(Rec, 1)), Mil(Fld(Rec, 2)));
            Obj.Orientation := StrToInt(Fld(Rec, 3));
            Obj.Style := StrToInt(Fld(Rec, 4));
            Obj.ShowNetName := (Fld(Rec, 5) = '1');
            Obj.Text := Fld(Rec, 6);
            Reg(Obj);
            Gfx := Gfx + 1;
        end
        else if Kind = 'O' then
        begin
            Obj := SchServer.SchObjectFactory(ePort, eCreate_GlobalCopy);
            Obj.Location := Point(Mil(Fld(Rec, 1)), Mil(Fld(Rec, 2)));
            Obj.Style := StrToInt(Fld(Rec, 3));
            Obj.IOType := StrToInt(Fld(Rec, 4));
            Obj.Name := Fld(Rec, 6);
            Obj.AutoSize := False;
            Obj.Width := Mil(Fld(Rec, 5));
            Reg(Obj);
            Gfx := Gfx + 1;
        end
        else if Kind = 'S' then
        begin
            Sym := SchServer.SchObjectFactory(eSheetSymbol, eCreate_GlobalCopy);
            Sym.Location := Point(Mil(Fld(Rec, 3)), Mil(Fld(Rec, 4)));
            Sym.XSize := Mil(Fld(Rec, 5));
            Sym.YSize := Mil(Fld(Rec, 6));
            Sym.SheetName.Text := Fld(Rec, 1);
            Sym.SheetFileName.Text := Fld(Rec, 2);
            Sym.SheetName.Location := Point(Sym.Location.X, Sym.Location.Y + MilsToCoord(100));
            Sym.SheetFileName.Location := Point(Sym.Location.X, Sym.Location.Y);
            PendingSym := True;  // registered once its entries are attached (see FlushSym)
            Gfx := Gfx + 1;
        end
        else if Kind = 'E' then
        begin
            Ent := SchServer.SchObjectFactory(eSheetEntry, eCreate_GlobalCopy);
            Ent.Name := Fld(Rec, 1);
            Ent.Side := StrToInt(Fld(Rec, 2));
            Ent.DistanceFromTop := Mil(Fld(Rec, 3));
            Ent.IOType := StrToInt(Fld(Rec, 4));
            // the entry's hotspot must be set: entries left at the default location all
            // sit on one point and the compiler joins them into one net
            if Ent.Side = 0 then
                Ent.Location := Point(Sym.Location.X, Sym.Location.Y - Ent.DistanceFromTop)
            else
                Ent.Location := Point(Sym.Location.X + Sym.XSize, Sym.Location.Y - Ent.DistanceFromTop);
            Sym.AddSchObject(Ent);
            Gfx := Gfx + 1;
        end
        else if Kind = 'D' then
        begin
            // D|ref|param|x|y|orient|just: place a part's designator, comment or parameter
            Found := nil;
            Iter := Doc.SchIterator_Create;
            Iter.AddFilter_ObjectSet(MkSet(eSchComponent));
            Prim := Iter.FirstSchObject;
            while Prim <> nil do
            begin
                if Prim.Designator.Text = Fld(Rec, 1) then Found := Prim;
                Prim := Iter.NextSchObject;
            end;
            Doc.SchIterator_Destroy(Iter);
            Param := nil;
            if Found <> nil then
            begin
                if Fld(Rec, 2) = 'Designator' then
                    Param := Found.Designator
                else if Fld(Rec, 2) = 'Comment' then
                    Param := Found.Comment
                else
                begin
                    Iter := Found.SchIterator_Create;
                    Iter.AddFilter_ObjectSet(MkSet(eParameter));
                    Prim := Iter.FirstSchObject;
                    while Prim <> nil do
                    begin
                        if Prim.Name = Fld(Rec, 2) then Param := Prim;
                        Prim := Iter.NextSchObject;
                    end;
                    Found.SchIterator_Destroy(Iter);
                end;
            end;
            if Param = nil then
            begin
                Errs := Errs + 1;
                Err := Err + 'no text ' + Fld(Rec, 1) + '.' + Fld(Rec, 2) + '; ';
            end
            else
            begin
                Param.Location := Point(Mil(Fld(Rec, 3)), Mil(Fld(Rec, 4)));
                Param.Orientation := StrToInt(Fld(Rec, 5));
                Param.Justification := StrToInt(Fld(Rec, 6));
                Gfx := Gfx + 1;
            end;
        end
        else if Kind = 'T' then
        begin
            Obj := SchServer.SchObjectFactory(eLabel, eCreate_GlobalCopy);
            Obj.Location := Point(Mil(Fld(Rec, 1)), Mil(Fld(Rec, 2)));
            Obj.Text := Fld(Rec, 3);
            Obj.Color := NoteColor;
            Reg(Obj);
            Gfx := Gfx + 1;
        end
        else if (Kind = 'J') or (Kind = 'N') then
        begin
            if Kind = 'J' then
                Obj := SchServer.SchObjectFactory(eJunction, eCreate_GlobalCopy)
            else
                Obj := SchServer.SchObjectFactory(eNoERC, eCreate_GlobalCopy);
            Obj.Location := Point(Mil(Fld(Rec, 1)), Mil(Fld(Rec, 2)));
            Reg(Obj);
            Gfx := Gfx + 1;
        end;
    end;
    if PendingSym then FlushSym;
    SchServer.ProcessControl.PostProcess(Doc, '');
    Lines.Free;
    SaveDoc(SheetPath);
    Summary := Summary + ExtractFileName(SheetPath) + ': placed=' + IntToStr(Placed) + ' graphics=' + IntToStr(Gfx) + ' errors=' + IntToStr(Errs) + ' ' + Err + #13#10;
end;

Summary := '';
NoteColor := 8404992;  // dark blue, marks sheet notes written by this script
SaveDoc('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.SchLib');
Jobs := TStringList.Create;
Jobs.LoadFromFile('C:\Users\Public\altium_mcp\jobs.txt');
for j := 0 to Jobs.Count - 1 do
    if Jobs[j] <> '' then
        ApplySheet(Fld(Jobs[j], 0), Fld(Jobs[j], 1));
Jobs.Free;
ResultText := Summary;
