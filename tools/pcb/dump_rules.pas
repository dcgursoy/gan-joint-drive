// Dump every GJD_ rule of GaN_Joint_Drive.PcbDoc for tools/pcb/check_rules.py.
// Script body for the Altium MCP run_altium_script sandbox (pass snapshot=[]:
// it changes nothing). Writes one line per rule:
//   name <TAB> priority <TAB> scope 1 <TAB> scope 2 <TAB> enabled (1/0)
// to the path in OutFile below.

var
    Board, It, R : IDispatch;
    L : TStringList;
    OutFile : String;

OutFile := 'C:\Users\Public\Documents\Altium\GaN_Joint_Drive\tools\pcb\board_rules.tsv';
Board := PCBServer.GetPCBBoardByPath('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbDoc');
L := TStringList.Create;
It := Board.BoardIterator_Create;
It.AddFilter_ObjectSet(MkSet(eRuleObject));
It.AddFilter_LayerSet(AllLayers);
It.AddFilter_Method(eProcessAll);
R := It.FirstPCBObject;
while R <> nil do
begin
    if Copy(R.Name, 1, 4) = 'GJD_' then
        L.Add(R.Name + #9 + IntToStr(R.Priority) + #9 + R.Scope1Expression + #9 + R.Scope2Expression + #9 + IntToStr(Ord(R.Enabled)));
    R := It.NextPCBObject;
end;
Board.BoardIterator_Destroy(It);
L.SaveToFile(OutFile);
ResultText := IntToStr(L.Count) + ' GJD rules written to ' + OutFile;
L.Free;
