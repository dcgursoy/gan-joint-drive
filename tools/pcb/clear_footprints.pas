// Remove every footprint from GaN_Joint_Drive.PcbLib before footprints.py's spec is
// re-applied (create_footprints_batch). The library is generated in full from
// tools/pcb/footprints.py, so nothing hand-made is lost. A library must keep at
// least one component, so an empty placeholder named _EMPTY stays in it.
// Script body for the Altium MCP run_altium_script sandbox.

var
    Lib, It, C, Keep : IDispatch;
    Victims : TInterfaceList;
    i, n : Integer;

Lib := PCBServer.GetPCBLibraryByPath('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbLib');
if Lib = nil then
begin
    ResultText := 'library not open';
    Exit;
end;
Keep := nil;
Victims := TInterfaceList.Create;
It := Lib.LibraryIterator_Create;
It.SetState_FilterAll;
C := It.FirstPCBObject;
while C <> nil do
begin
    if C.Name = '_EMPTY' then Keep := C else Victims.Add(C);
    C := It.NextPCBObject;
end;
Lib.LibraryIterator_Destroy(It);
if Keep = nil then
begin
    Keep := PCBServer.CreatePCBLibComp;
    Keep.Name := '_EMPTY';
    Lib.RegisterComponent(Keep);
end;
n := Victims.Count;
for i := 0 to n - 1 do
    Lib.RemoveComponent(Victims.Items[i]);
Victims.Free;
Lib.Board.ViewManager_FullUpdate;
SaveDoc('C:\Users\Public\Documents\Altium\GaN_Joint_Drive\GaN_Joint_Drive.PcbLib');
ResultText := 'removed ' + IntToStr(n) + ' footprints';
